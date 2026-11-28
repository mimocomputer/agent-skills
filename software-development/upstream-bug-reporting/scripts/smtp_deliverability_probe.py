#!/usr/bin/env python3
"""Probe whether a mail destination will accept mail from a given sender.

Opens an SMTP session to the destination's MX, runs EHLO / MAIL FROM / RCPT TO
and prints the reply codes.  It stops before DATA, so no message is sent.

    ./smtp_deliverability_probe.py <mx-host> <sender@addr> <rcpt@addr>

Reply codes to read:
    250  accepted at this stage
    451  greylisted (postgrey and friends): a retry from the SAME source IP
         after ~5 minutes is accepted, but a provider with rotating egress IPs
         (Amazon SES, and everything built on it) never passes, and the mail is
         silently dropped rather than bounced.
    4xx/5xx otherwise  deferred or hard-blocked

The remote server greylists the source IP of this probe, so run it from the
machine that will actually send the mail.
"""
import socket
import sys


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    host, sender, rcpt = sys.argv[1:4]
    s = socket.create_connection((host, 25), timeout=20)
    f = s.makefile("rwb")

    def cmd(line=None):
        if line is not None:
            f.write((line + "\r\n").encode())
            f.flush()
        out = []
        while True:
            resp = f.readline().decode("utf-8", "replace").rstrip("\r\n")
            if not resp:
                break
            out.append(resp)
            if len(resp) > 3 and resp[3] == "-":
                continue
            break
        return out

    try:
        for line in cmd():
            print("S:", line)
        for c in (f"EHLO {socket.gethostname()}",
                  f"MAIL FROM:<{sender}>",
                  f"RCPT TO:<{rcpt}>"):
            print("C:", c)
            for line in cmd(c):
                print("S:", line)
        print("C: QUIT")
        cmd("QUIT")
    finally:
        s.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
