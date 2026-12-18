import socket, struct, time, select, sys

class Rcon:
    def __init__(self, host='127.0.0.1', port=25575, password='test', timeout=5):
        self.sock = socket.create_connection((host, port), timeout=timeout)
        self.sock.settimeout(timeout)
        self.rid = 0
        self._send(3, password)
        rid, typ, payload = self._recv()
        if rid == -1:
            raise RuntimeError('RCON auth failed')
    def _send(self, typ, payload):
        self.rid += 1
        body = struct.pack('<ii', self.rid, typ) + payload.encode('utf-8') + b'\x00\x00'
        self.sock.sendall(struct.pack('<i', len(body)) + body)
    def _recvn(self, n):
        data = b''
        while len(data) < n:
            chunk = self.sock.recv(n - len(data))
            if not chunk:
                raise EOFError('connection closed')
            data += chunk
        return data
    def _recv(self):
        (length,) = struct.unpack('<i', self._recvn(4))
        body = self._recvn(length)
        rid, typ = struct.unpack('<ii', body[:8])
        payload = body[8:-2].decode('utf-8', errors='replace')
        return rid, typ, payload
    def cmd(self, command):
        self._send(2, command)
        out = []
        deadline = time.time() + 15
        while time.time() < deadline:
            r, _, p = self.recv_available(0.15)
            if r is None:
                if out: break
                continue
            out.append(p)
            if len(p) < 4000:
                break
        return ''.join(out)
    def recv_available(self, wait):
        ready, _, _ = select.select([self.sock], [], [], wait)
        if not ready:
            return None, None, None
        return self._recv()
    def close(self):
        try: self.sock.close()
        except Exception: pass

if __name__ == '__main__':
    rc = Rcon()
    print(rc.cmd('list'))
    rc.close()
