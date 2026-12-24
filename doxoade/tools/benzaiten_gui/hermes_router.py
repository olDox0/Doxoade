# doxoade/tools/benzaiten_gui/hermes_router.py
"""
Hermes Router — Ponte bidirecional JS <-> Python para Benzaiten.
Recebe mensagens via webview_bind("__dx_send__") e envia respostas via eval_js.
"""
import json
import logging
from typing import Any, Callable, Dict, Optional

log = logging.getLogger(__name__)


class HermesRouter:
    """Roteador de ações JS -> Python com resposta assíncrona."""

    def __init__(self, window):
        self.window = window
        self._actions: Dict[str, Callable] = {}

        # Registrar o callback nativo no window (C++ -> Python)
        if hasattr(window, 'set_msg_callback'):
            window.set_msg_callback(self._on_message)
            log.info("[HERMES] Router inicializado e escutando __dx_send__.")

    def register_action(self, action_name: str, handler: Callable) -> None:
        """
        Registra um handler para uma ação.
        Uso: router.register_action("ping", my_handler)
        NÃO é decorador — é chamada direta com 2 argumentos.
        """
        self._actions[action_name] = handler
        log.info("[HERMES] Ação '%s' registrada.", action_name)

    def _on_message(self, raw_msg: str) -> None:
        """Callback invocado pelo C++ quando o JS chama window.__dx_send__()."""
        try:
            msg = json.loads(raw_msg)
        except (json.JSONDecodeError, TypeError) as e:
            log.error("[HERMES] JSON inválido recebido: %s | raw: %.200s", e, raw_msg)
            return

        req_id = msg.get("id", "")
        action = msg.get("action", "")
        payload = msg.get("payload", {})

        if not req_id:
            log.warning("[HERMES] Mensagem sem 'id', ignorando: %.200s", raw_msg)
            return

        handler = self._actions.get(action)
        if not handler:
            log.warning("[HERMES] Ação não registrada: '%s'", action)
            self._send_response(req_id, "error", {"message": f"Unknown action: {action}"})
            return

        try:
            result = handler(payload)
            # ── SUCESSO: handler executou sem exceção ──────────────────────
            if result is None:
                result = {}
            self._send_response(req_id, "success", result)
        except Exception as e:
            log.error("[HERMES] Handler '%s' falhou: %s", action, e, exc_info=True)
            self._send_response(req_id, "error", {"message": str(e)})

    def _send_response(self, req_id: str, status: str, payload: Any) -> None:
        """
        Envia resposta Python -> JS via eval_js.
        Formato JS: window.__dx_receive__('{"id":"...","status":"success","payload":{...}}');
        """
        # Monta o objeto de resposta
        response_obj = {
            "id": req_id,
            "status": status,
            "payload": payload if status == "success" else {},
        }
        if status == "error":
            response_obj["error"] = str(payload.get("message", "Unknown error")) if isinstance(payload, dict) else str(payload)

        # Serializa como JSON válido (aspas duplas, UTF-8)
        try:
            json_str = json.dumps(response_obj, ensure_ascii=False)
        except (TypeError, ValueError) as e:
            log.error("[HERMES] Falha ao serializar resposta: %s", e)
            return

        # Escapa para embedding em string JS com aspas simples
        # Aspas simples -> \' | Backslash -> \\\\ | Newlines -> \\n
        safe_json = (json_str
                     .replace("\\", "\\\\")
                     .replace("'", "\\'")
                     .replace("\n", "\\n")
                     .replace("\r", "\\r"))

        js_code = f"window.__dx_receive__('{safe_json}');"

        log.info("[HERMES] 📤 ENVIANDO RESPOSTA")
        log.info("[HERMES] 🆔 Request ID: %s", req_id)
        log.info("[HERMES] 📏 Tamanho JS: %d bytes", len(js_code))

        try:
            self.window.eval_js(js_code)
            log.info("[HERMES] ✅ eval_js() chamado com sucesso")
        except Exception as e:
            log.error("[HERMES] eval_js FALHOU: %s", e, exc_info=True)
