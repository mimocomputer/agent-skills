#!/usr/bin/env python3
"""Spike: GPT-Live-1.1 ueber WebRTC ansprechen (ohne Umbau am Asterisk-Stack).

Beweist: das API-Projekt kann eine Live-Session per WebRTC aufbauen, eine Frage als
Audio einspeisen und die gesprochene Antwort als Audio zurueckholen. Kein SIP, keine
Firewall-Aenderung -- nur ausgehendes WebRTC. Gemessen: Session-Antwort 201 in ~0.6 s,
Audio rein -> input_transcript, Antwort -> output_transcript + eingehende Audio-Spur.

Setup (aarch64):
    uv venv --python 3.12 .venv && . .venv/bin/activate
    uv pip install aiortc httpx
    export OPENAI_API_KEY=...        # aus $HERMES_HOME/.env

Aufruf:
    LIVE_WAIT=16 python gpt_live_webrtc_spike.py frage.wav antwort.wav

Die Frage-WAV kann z. B. mit Piper erzeugt werden:
    from piper import PiperVoice; ...  # synthesize_wav("Was ist die Hauptstadt von Portugal?")

Hinweise:
- DataChannel-Label ist "oai-events".
- Die Antwort-SDP liegt unter `transport.sdp`, die Session-ID unter `session.id`.
- KEIN reiner WebSocket-Transport: wss://api.openai.com/v1/live wird abgelehnt.
- Die Realtime-Events conversation.item.create/response.create gelten hier nicht.
"""
import asyncio, json, os, sys, time
import httpx
from aiortc import RTCPeerConnection, RTCSessionDescription, RTCIceServer, RTCConfiguration
from aiortc.contrib.media import MediaPlayer
import av

API_KEY = os.environ["OPENAI_API_KEY"]
MODEL = os.environ.get("LIVE_MODEL", "gpt-live-1.1")
URL = "https://api.openai.com/v1/live/sessions"


async def main(question_wav, answer_wav):
    pc = RTCPeerConnection(RTCConfiguration(
        iceServers=[RTCIceServer(urls="stun:stun.l.google.com:19302")]))
    dc = pc.createDataChannel("oai-events")

    events, in_txt, out_txt = [], [], []
    done = asyncio.Event()
    t_ref, t_first_out = [None], [None]

    @dc.on("message")
    def _msg(m):
        try:
            ev = json.loads(m)
        except Exception:
            return
        t = ev.get("type") or ""
        events.append(t)
        if t.endswith("input_transcript.delta"):
            in_txt.append(ev.get("delta", ""))
        if t.endswith("output_transcript.delta"):
            out_txt.append(ev.get("delta", ""))
            if t_first_out[0] is None and t_ref[0] is not None:
                t_first_out[0] = time.perf_counter() - t_ref[0]
        if t in ("session.started", "error", "session.closed"):
            print(f"[dc] {t}: {json.dumps(ev)[:200]}")
        if t in ("error", "session.closed"):
            done.set()

    player = MediaPlayer(question_wav)
    if player.audio is None:
        raise SystemExit("keine Audiospur in der Frage-WAV")
    pc.addTrack(player.audio)

    out = av.open(answer_wav, mode="w")
    ostream = out.add_stream("pcm_s16le", rate=48000)

    @pc.on("track")
    def _track(track):
        async def rec():
            while True:
                try:
                    frame = await track.recv()
                except Exception:
                    break
                for pkt in ostream.encode(frame):
                    out.mux(pkt)
        asyncio.ensure_future(rec())

    offer = await pc.createOffer()
    await pc.setLocalDescription(offer)
    while pc.iceGatheringState != "complete":
        await asyncio.sleep(0.1)

    body = {"session": {"model": MODEL,
                        "instructions": "Du bist ein knapper Telefonassistent. Antworte auf "
                                        "Deutsch in ein bis zwei kurzen Saetzen."},
            "transport": {"type": "webrtc", "sdp": pc.localDescription.sdp}}
    t0 = time.perf_counter()
    async with httpx.AsyncClient(timeout=30) as cx:
        r = await cx.post(URL, headers={"Authorization": f"Bearer {API_KEY}",
                                        "Content-Type": "application/json"}, json=body)
    print(f"[http] {r.status_code} in {time.perf_counter()-t0:.2f}s")
    if r.status_code >= 300:
        print(r.text[:600]); await pc.close(); return 1
    data = r.json()
    sdp = ((data.get("transport") or {}).get("sdp") or data.get("sdp"))
    print("[http] Session-ID:", (data.get("session") or {}).get("id"))
    if not sdp:
        print("kein SDP:", json.dumps(data)[:400]); await pc.close(); return 1

    await pc.setRemoteDescription(RTCSessionDescription(sdp=sdp, type="answer"))
    t_ref[0] = time.perf_counter()
    for _ in range(150):
        if "session.started" in events or done.is_set():
            break
        await asyncio.sleep(0.1)
    print("[pc] Verbindung:", pc.connectionState)

    await asyncio.sleep(float(os.environ.get("LIVE_WAIT", "16")))
    print("[dc] EINGANG:", "".join(in_txt).strip()[:500])
    print("[dc] AUSGANG:", "".join(out_txt).strip()[:500])
    print("[zeit] erste Ausgabe nach answer:",
          f"{t_first_out[0]:.2f}s" if t_first_out[0] is not None else "keine")
    await pc.close()
    out.close()
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main(sys.argv[1], sys.argv[2])))
