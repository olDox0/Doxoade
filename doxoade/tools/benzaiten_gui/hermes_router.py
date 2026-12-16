# doxoade/tools/benzaiten_gui/hermes_router.py
# -*- coding: utf-8 -*-
"""
Hermes Router — Camada de Mensageria Genérica para o Benzaiten.
Transforma a DLL C (dxgui) em uma API de ações assíncronas via JSON.
Qualquer projeto Doxoade pode usar este router para comunicar com o WebView2.
"""
import json
import logging
import traceback


class HermesRouter:
    def __init__(self, window):
        self.window = window
        self._handlers = {}
        self._observers = []
        self.window.on_message(self._handle_raw_message)
        logging.info("[HERMES] Router inicializado e escutando __dx_send__.")

    def register_action(self, action_name: str, handler: callable):
        self._handlers[action_name] = handler
        logging.info(f"[HERMES] Ação '{action_name}' registrada.")

    def observe(self, fn):
        """Observador de mensagens brutas (debug/telemetria).
        NÃO toca em window.on_message — o dono do callback é o Router."""
        self._observers.append(fn)
        return fn

    def _handle_raw_message(self, raw_msg):
        try:
            if isinstance(raw_msg, bytes):
                msg_str = raw_msg.decode("utf-8")
            elif isinstance(raw_msg, str):
                msg_str = raw_msg
            else:
                msg_str = str(raw_msg)
            msg_str = msg_str.strip('"').strip("'")
            request = json.loads(msg_str)
        except Exception as e:
            logging.error(f"[HERMES] Falha ao parsear mensagem JS: {e} | Raw: {raw_msg}")
            return

        for ob in self._observers:
            try:
                ob(msg_str)
            except Exception as e:
                logging.error(f"[HERMES] Observador falhou: {e}")

        req_id = request.get("id", "unknown")
        action = request.get("action")
        payload = request.get("payload", {})
        logging.info(f"[HERMES] <- JS->PY id={req_id} action={action}")

        if action not in self._handlers:
            logging.warning(f"[HERMES] Ação desconhecida: {action}")
            self._send_response(req_id, "error", {"message": f"Ação desconhecida: {action}"})
            return
        try:
            res = self._handlers[action](payload)
            self._send_response(req_id, "success", res or {})
        except Exception as e:
            tb = traceback.format_exc()
            logging.error(f"[HERMES] Erro no handler '{action}': {tb}")
            self._send_response(req_id, "error", {"message": str(e)})

    def _send_response(self, req_id: str, sts: str, payload: dict):
        response = {"id": req_id, "status": sts, "payload": payload}
        json_str = json.dumps(response, ensure_ascii=False)
        safe_json = (json_str.replace("\\", "\\\\").replace("'", "\\'")
                     .replace("\n", "\\n").replace("\r", "\\r"))
        js_code = f"window.__dx_receive__('{safe_json}');"
        logging.info(f"[HERMES] -> PY->JS id={req_id} status={sts} len={len(js_code)}")
        try:
            self.window.eval_js(js_code)
            logging.debug(f"[HERMES] eval_js ok id={req_id}")
        except Exception as e:
            logging.error(f"[HERMES] eval_js FALHOU id={req_id}: {e}", exc_info=True)
