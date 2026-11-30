"""All model I/O: OpenRouter transport, configuration, bounded retries and tracing."""
from __future__ import annotations

import json
import math
import os
import re
import shlex
import socket
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Mapping
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
ENDPOINT = 'https://openrouter.ai/api/v1/chat/completions'


class LLMError(RuntimeError):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


class ConfigurationError(LLMError):
    pass


class ResponseError(LLMError):
    pass


def load_settings(path: Path, environ: Mapping[str, str]) -> dict[str, str]:
    """Small .env subset: KEY=value, quoted values, export, comments; no expansion."""
    settings: dict[str, str] = {}
    if path.exists():
        for number, line in enumerate(path.read_text().splitlines(), 1):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            if line.startswith('export '):
                line = line[7:].strip()
            key, separator, raw = line.partition('=')
            if not separator or not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', key.strip()):
                raise ConfigurationError('invalid_env', f'Invalid .env assignment at line {number}.')
            try:
                tokens = shlex.split(raw, comments=True, posix=True)
            except ValueError:
                raise ConfigurationError('invalid_env', f'Invalid .env quoting at line {number}.') from None
            if len(tokens) > 1:
                raise ConfigurationError('invalid_env', f'Quote values with spaces in .env line {number}.')
            settings[key.strip()] = tokens[0] if tokens else ''
    settings.update(environ)
    return settings


@dataclass(frozen=True)
class Settings:
    api_key: str = field(repr=False)
    model: str
    timeout: float = 30.0
    max_retries: int = 2
    max_tokens: int = 1200
    trace_path: Path | None = None
    reasoning: str = 'auto'

    @classmethod
    def from_env(cls, path: Path | None = None, environ: Mapping[str, str] | None = None) -> Settings:
        values = load_settings(path or ROOT / '.env', os.environ if environ is None else environ)
        missing = [k for k in ['OPENROUTER_API_KEY', 'OPENROUTER_MODEL'] if not values.get(k, '').strip()]
        if missing:
            raise ConfigurationError('missing_configuration', 'Set ' + ', '.join(missing) + ' in .env or environment.')
        try:
            timeout = float(values.get('OPENROUTER_TIMEOUT_SECONDS', '30'))
            retries = int(values.get('OPENROUTER_MAX_RETRIES', '2'))
            tokens = int(values.get('OPENROUTER_MAX_TOKENS', '1200'))
        except ValueError:
            raise ConfigurationError('invalid_configuration', 'Timeout/retries/max tokens must be numeric.') from None
        if not math.isfinite(timeout) or not 1 <= timeout <= 120 or not 0 <= retries <= 3 or not 16 <= tokens <= 4096:
            raise ConfigurationError('invalid_configuration', 'Use timeout 1–120s, retries 0–3, max tokens 16–4096.')
        reasoning = values.get('OPENROUTER_REASONING', 'auto').lower()
        if reasoning not in ['auto', 'off', 'on']:
            raise ConfigurationError('invalid_configuration', 'OPENROUTER_REASONING must be auto/off/on.')
        return cls(values['OPENROUTER_API_KEY'].strip(), values['OPENROUTER_MODEL'].strip(), timeout, retries, tokens,
                   Path(values['LLM_TRACE_PATH']) if values.get('LLM_TRACE_PATH') else None, reasoning)


def strict_json(content: str) -> Any:
    def pairs(items: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in items:
            if key in result:
                raise ValueError('duplicate key')
            result[key] = value
        return result
    def constant(_: str) -> None:
        raise ValueError('nonfinite constant')
    try:
        return json.loads(content, object_pairs_hook=pairs, parse_constant=constant)
    except (ValueError, TypeError):
        raise ResponseError('invalid_json', 'Model/API response is not strict JSON.') from None


def validate_schema(value: Any, schema: dict[str, Any], path: str = '$') -> None:
    """Validate the intentionally small JSON Schema subset used by our contracts."""
    types = schema.get('type')
    types = types if isinstance(types, list) else [types]
    matches = {'object': isinstance(value, dict), 'array': isinstance(value, list),
               'string': isinstance(value, str), 'boolean': type(value) is bool, 'null': value is None}
    if not any(matches.get(t, False) for t in types):
        raise ResponseError('invalid_schema', f'Wrong response type at {path}.')
    if 'enum' in schema and value not in schema['enum']:
        raise ResponseError('invalid_schema', f'Unexpected response enum at {path}.')
    if isinstance(value, dict):
        properties = schema.get('properties', {})
        if not set(schema.get('required', [])) <= set(value) or (schema.get('additionalProperties') is False and set(value) - set(properties)):
            raise ResponseError('invalid_schema', f'Missing/extra response fields at {path}.')
        for key, item in value.items():
            if key in properties:
                validate_schema(item, properties[key], f'{path}.{key}')
    if isinstance(value, list):
        if schema.get('uniqueItems') and len({json.dumps(x, sort_keys=True) for x in value}) != len(value):
            raise ResponseError('invalid_schema', f'Duplicate response items at {path}.')
        for item in value:
            validate_schema(item, schema['items'], path + '[]')


def provider_schema(schema: Any) -> Any:
    """Keep strict object/type contracts; enforce uniqueness locally for provider compatibility."""
    if isinstance(schema, dict):
        return {key: provider_schema(value) for key,value in schema.items() if key != 'uniqueItems'}
    if isinstance(schema, list):
        return [provider_schema(value) for value in schema]
    return schema


def http_transport(request: Request, timeout: float) -> dict[str, Any]:
    with urlopen(request, timeout=timeout) as response:
        try:
            return strict_json(response.read().decode('utf-8'))
        except UnicodeDecodeError:
            raise ResponseError('invalid_encoding', 'OpenRouter response is not UTF-8 JSON.') from None


class OpenRouterClient:
    def __init__(self, settings: Settings, transport: Callable[..., dict[str, Any]] = http_transport,
                 sleep: Callable[[float], None] = time.sleep):
        self.settings = settings
        self.transport = transport
        self.sleep = sleep
        self.last_trace: dict[str, Any] | None = None

    def _trace(self, trace: dict[str, Any]) -> None:
        self.last_trace = trace
        if self.settings.trace_path:
            self.settings.trace_path.parent.mkdir(parents=True, exist_ok=True)
            with self.settings.trace_path.open('a') as handle:
                handle.write(json.dumps(trace) + '\n')

    def complete(self, prompt: str, payload: dict[str, Any], schema: dict[str, Any], name: str) -> dict[str, Any]:
        body = {'model': self.settings.model, 'temperature': 0, 'max_tokens': self.settings.max_tokens,
                'messages': [{'role': 'system', 'content': prompt}, {'role': 'user', 'content': json.dumps(payload)}],
                'response_format': {'type': 'json_schema', 'json_schema': {'name': name, 'strict': True, 'schema': provider_schema(schema)}},
                'provider': {'require_parameters': True}}
        if self.settings.reasoning != 'auto':
            body['reasoning'] = {'enabled': self.settings.reasoning == 'on'}
        request = Request(ENDPOINT, data=json.dumps(body).encode(),
                          headers={'Authorization': 'Bearer ' + self.settings.api_key, 'Content-Type': 'application/json'}, method='POST')
        trace: dict[str, Any] = {'call_id': str(uuid.uuid4()), 'component': name, 'requested_model': self.settings.model}
        start = time.monotonic()
        try:
            for attempt in range(self.settings.max_retries + 1):
                trace['attempts'] = attempt + 1
                try:
                    response = self.transport(request, timeout=self.settings.timeout)
                    result = self._parse(response, schema, trace)
                    trace['status'] = 'ok'
                    return result
                except HTTPError as exc:
                    status = exc.code
                    detail = ''
                    if status == 400:
                        try:
                            error_body = json.loads(exc.read(4096).decode('utf-8'))
                            remote_error = error_body.get('error', {})
                            detail = str(remote_error.get('message', ''))
                            raw = remote_error.get('metadata', {}).get('raw')
                            if isinstance(raw, str):
                                try:
                                    nested = json.loads(raw)
                                    nested_message = nested.get('error', {}).get('message')
                                    if isinstance(nested_message, str):
                                        detail += ': ' + nested_message
                                except (ValueError, AttributeError, TypeError):
                                    pass
                            detail = detail.replace(self.settings.api_key, '[REDACTED]')[:350]
                        except (ValueError, AttributeError, TypeError, OSError):
                            detail = ''
                    exc.close()
                    if status not in [408, 429] and not 500 <= status <= 599:
                        messages = {401: 'OpenRouter key rejected.', 402: 'OpenRouter credits unavailable.',
                                    403: 'OpenRouter access denied.', 400: 'Model/request does not support the structured-output contract.',
                                    404: 'Configured OpenRouter model/endpoint is unavailable.'}
                        message = messages.get(status, f'OpenRouter HTTP {status}.')
                        if status == 400 and detail:
                            message += ' Provider detail: ' + detail
                        raise LLMError(f'http_{status}', message) from None
                    error = LLMError(f'http_{status}', f'OpenRouter HTTP {status}; retry budget exhausted.')
                except (URLError, TimeoutError, socket.timeout, ConnectionError):
                    error = LLMError('network_unavailable', 'OpenRouter connection failed or timed out; retry budget exhausted.')
                if attempt == self.settings.max_retries:
                    raise error
                self.sleep(min(0.5 * 2 ** attempt, 2.0))
        except LLMError as exc:
            trace.update(status='error', error_code=exc.code)
            raise
        finally:
            trace['elapsed_seconds'] = round(time.monotonic() - start, 4)
            self._trace(trace)
        raise LLMError('unreachable', 'No OpenRouter response.')

    @staticmethod
    def _parse(response: dict[str, Any], schema: dict[str, Any], trace: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(response, dict):
            raise ResponseError('invalid_envelope', 'OpenRouter response must be an object.')
        for key in ['id', 'model']:
            if isinstance(response.get(key), str):
                trace['response_' + key] = response[key]
        usage = response.get('usage', {})
        if isinstance(usage, dict):
            trace['tokens'] = {key: usage[key] for key in ['prompt_tokens', 'completion_tokens', 'total_tokens'] if type(usage.get(key)) is int}
        if response.get('error'):
            raise LLMError('provider_error', 'OpenRouter provider returned an error; check model availability and credits.')
        try:
            choices = response['choices']
            if not isinstance(choices, list) or not choices or not isinstance(choices[0], dict):
                raise ResponseError('invalid_envelope', 'OpenRouter response choices must contain a message object.')
            choice = choices[0]
            message = choice['message']
            if not isinstance(message, dict):
                raise ResponseError('invalid_envelope', 'OpenRouter message must be an object.')
            reason = choice.get('finish_reason')
            trace['finish_reason'] = reason if reason in ['stop', 'length', 'tool_calls', 'content_filter', 'error', None] else 'other'
            trace['refused'] = bool(message.get('refusal'))
            if reason not in ['stop', None] or message.get('refusal'):
                raise ResponseError('incomplete_response', 'Model refused or did not finish the structured response.')
            content = message['content']
            if not isinstance(content, str):
                raise ResponseError('invalid_content', 'Model response content must be a JSON string.')
        except (KeyError, IndexError, TypeError):
            raise ResponseError('invalid_envelope', 'OpenRouter response has no completed message.') from None
        result = strict_json(content)
        validate_schema(result, schema)
        # Store only identifiers/model, never prompts, raw errors, inputs, outputs or credentials.
        for key in ['id', 'model']:
            if isinstance(response.get(key), str):
                trace['response_' + key] = response[key]
        return result


class ToolCallingClient(OpenRouterClient):
    """Separate native-tool path; existing structured completion behavior is unchanged."""
    def tool_turn(self, messages: list[dict[str, Any]], tools: list[dict[str, Any]]) -> dict[str, Any]:
        if self.settings.max_retries != 0:
            raise ConfigurationError('unsafe_tool_retries', 'Tool-agent uses zero network retries; resume from durable checkpoints.')
        body = {'model': self.settings.model, 'messages': messages, 'tools': tools,
                'tool_choice': 'auto', 'temperature': 0, 'max_tokens': self.settings.max_tokens,
                'provider': {'order': ['nvidia'], 'allow_fallbacks': False, 'require_parameters': True}}
        if self.settings.reasoning != 'auto':
            body['reasoning'] = {'enabled': self.settings.reasoning == 'on'}
        request = Request(ENDPOINT, data=json.dumps(body).encode(),
                          headers={'Authorization': 'Bearer ' + self.settings.api_key, 'Content-Type': 'application/json'}, method='POST')
        trace = {'call_id': str(uuid.uuid4()), 'component': 'leave_agent', 'requested_model': self.settings.model,
                 'attempts': 1, 'started_at': time.time()}
        start = time.monotonic()
        try:
            response = self.transport(request, timeout=self.settings.timeout)
            if not isinstance(response, dict):
                raise ResponseError('invalid_envelope', 'Expected an API object.')
            trace.update(response_id=response.get('id'), response_model=response.get('model'), provider=response.get('provider'), usage=response.get('usage'))
            if response.get('error'):
                raise LLMError('provider_error', 'Provider returned an error.')
            choices = response.get('choices')
            if not isinstance(choices, list) or not choices or not isinstance(choices[0], dict):
                raise ResponseError('invalid_envelope', 'Native tool response needs a choice object.')
            choice = choices[0]
            message = choice.get('message')
            if not isinstance(message, dict):
                raise ResponseError('invalid_envelope', 'Native tool response needs a message object.')
            reason = choice.get('finish_reason')
            trace['finish_reason'] = reason
            if message.get('refusal') or reason not in ('stop', 'tool_calls'):
                raise ResponseError('incomplete_response', 'Expected completed native tool calls or final JSON.')
            if reason == 'tool_calls':
                calls = message.get('tool_calls')
                if not isinstance(calls, list) or not 1 <= len(calls) <= 4:
                    raise ResponseError('invalid_tool_calls', 'One to four tool calls required.')
                schemas = {t['function']['name']: t['function']['parameters'] for t in tools}
                ids = set()
                for call in calls:
                    if not isinstance(call, dict) or set(call) - {'id', 'type', 'function', 'index'} or call.get('type') != 'function' or not isinstance(call.get('id'), str) or not call['id'] or call['id'] in ids:
                        raise ResponseError('invalid_tool_calls', 'Invalid or repeated tool call ID.')
                    ids.add(call['id'])
                    function = call.get('function', {})
                    if not isinstance(function, dict) or set(function) != {'name', 'arguments'} or not isinstance(function['name'], str) or function['name'] not in schemas:
                        raise ResponseError('invalid_tool_calls', 'Unknown tool/function arguments.')
                    args = strict_json(function['arguments'])
                    validate_schema(args, schemas[function['name']])
                result = {'role': 'assistant', 'content': message.get('content'), 'tool_calls': calls}
            else:
                if message.get('tool_calls'):
                    raise ResponseError('invalid_tool_calls', 'Tool calls require tool_calls finish reason.')
                result = {'role': 'assistant', 'content': message.get('content')}
            trace['status'] = 'ok'
            return result
        except HTTPError as error:
            trace.update(status='error', error_code='http_' + str(error.code))
            error.close()
            raise LLMError('http_' + str(error.code), 'OpenRouter HTTP error; no retry or key rotation.') from None
        except (URLError, TimeoutError, socket.timeout, ConnectionError):
            trace.update(status='error', error_code='network_unavailable')
            raise LLMError('network_unavailable', 'Tool-model connection unavailable; no automatic retry.') from None
        except LLMError as error:
            trace.update(status='error', error_code=error.code)
            raise
        finally:
            trace['elapsed_seconds'] = round(time.monotonic() - start, 4)
            self._trace(trace)
