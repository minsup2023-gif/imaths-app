"""Căn lề (zipalign) + ký APK v1 (JAR) + v2 (APK Signature Scheme v2) bằng Python thuần.
python3 sign.py in.apk out.apk key.pem cert.pem"""
import sys, zipfile, struct, hashlib, base64, io, datetime
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.serialization import pkcs7
from cryptography.x509.oid import NameOID

def make_key(kp, cp, cn):
    k = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    n = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, cn), x509.NameAttribute(NameOID.ORGANIZATION_NAME, 'nhomtoan.com'), x509.NameAttribute(NameOID.COUNTRY_NAME, 'VN')])
    now = datetime.datetime(2026, 11, 30)
    c = (x509.CertificateBuilder().subject_name(n).issuer_name(n).public_key(k.public_key()).serial_number(x509.random_serial_number())
         .not_valid_before(now).not_valid_after(now + datetime.timedelta(days=365 * 40)).sign(k, hashes.SHA256()))
    open(kp, 'wb').write(k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    open(cp, 'wb').write(c.public_bytes(serialization.Encoding.PEM))

def write_aligned(entries, out):
    """entries: list of (name, data, compress). Ghi zip, mục STORED căn 4 byte (so 16KB cho .so)."""
    buf = io.BytesIO(); cd = []
    for name, data, comp in entries:
        nb = name.encode()
        zi_crc = zipfile.crc32(data) & 0xffffffff
        if comp:
            import zlib
            co = zlib.compressobj(9, zlib.DEFLATED, -15); cdata = co.compress(data) + co.flush(); method = 8
        else:
            cdata = data; method = 0
        off = buf.tell()
        extra = b''
        if method == 0:
            pad = (4 - (off + 30 + len(nb)) % 4) % 4
            extra = b'\x00' * pad
        dt = (0, 33)  # time, date 1980-01-01
        buf.write(struct.pack('<IHHHHHIIIHH', 0x04034b50, 20, 0x800, method, dt[0], dt[1], zi_crc, len(cdata), len(data), len(nb), len(extra)) + nb + extra + cdata)
        cd.append(struct.pack('<IHHHHHHIIIHHHHHII', 0x02014b50, 20, 20, 0x800, method, dt[0], dt[1], zi_crc, len(cdata), len(data), len(nb), 0, 0, 0, 0, 0, off) + nb)
    cdo = buf.tell(); cdb = b''.join(cd)
    buf.write(cdb)
    buf.write(struct.pack('<IHHHHIIH', 0x06054b50, 0, 0, len(cd), len(cd), len(cdb), cdo, 0))
    open(out, 'wb').write(buf.getvalue())

def v1_entries(entries, key, cert):
    files = [(n, d) for n, d, c in entries if not n.startswith('META-INF/')]
    mf = 'Manifest-Version: 1.0\r\nCreated-By: nhomtoan.com\r\n\r\n'
    sections = []
    for n, d in files:
        s = f'Name: {n}\r\nSHA-256-Digest: {base64.b64encode(hashlib.sha256(d).digest()).decode()}\r\n\r\n'
        sections.append((n, s)); mf += s
    sf = 'Signature-Version: 1.0\r\nCreated-By: nhomtoan.com\r\nX-Android-APK-Signed: 2\r\n'
    sf += f'SHA-256-Digest-Manifest: {base64.b64encode(hashlib.sha256(mf.encode()).digest()).decode()}\r\n\r\n'
    for n, s in sections:
        sf += f'Name: {n}\r\nSHA-256-Digest: {base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()}\r\n\r\n'
    sig = pkcs7.PKCS7SignatureBuilder().set_data(sf.encode()).add_signer(cert, key, hashes.SHA256()).sign(serialization.Encoding.DER, [pkcs7.PKCS7Options.DetachedSignature, pkcs7.PKCS7Options.NoAttributes])
    return [('META-INF/MANIFEST.MF', mf.encode(), True), ('META-INF/CERT.SF', sf.encode(), True), ('META-INF/CERT.RSA', sig, True)] + [(n, d, c) for n, d, c in entries if not n.startswith('META-INF/')]

def lp(b): return struct.pack('<I', len(b)) + b

def v2_sign(apk, key, cert, out):
    eocd = apk.rfind(b'PK\x05\x06')
    cd_size, cd_off = struct.unpack('<II', apk[eocd + 12:eocd + 20])
    contents, cdir, eo = apk[:cd_off], apk[cd_off:cd_off + cd_size], apk[eocd:]
    def chunks(b):
        return [b[i:i + 1048576] for i in range(0, len(b), 1048576)]
    def digest(eocd_bytes):
        ds = []
        for part in (contents, cdir, eocd_bytes):
            for c in chunks(part):
                ds.append(hashlib.sha256(b'\xa5' + struct.pack('<I', len(c)) + c).digest())
        return hashlib.sha256(b'\x5a' + struct.pack('<I', len(ds)) + b''.join(ds)).digest()
    # EOCD trong digest: offset CD trỏ vào vị trí bắt đầu signing block (= cd_off)
    dg = digest(eo)
    ALG = 0x0103  # RSASSA-PKCS1-v1_5 + SHA2-256
    der = cert.public_bytes(serialization.Encoding.DER)
    pub = key.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    digests = lp(lp(struct.pack('<I', ALG) + lp(dg)))
    certs = lp(lp(der))
    signed = lp(digests) [4:] if False else None
    signed_data = lp(lp(struct.pack('<I', ALG) + lp(dg))) + lp(lp(der)) + lp(b'')
    sig = key.sign(signed_data, padding.PKCS1v15(), hashes.SHA256())
    signer = lp(signed_data) + lp(lp(struct.pack('<I', ALG) + lp(sig))) + lp(pub)
    v2 = lp(lp(signer))
    pair = struct.pack('<Q', 4 + len(v2)) + struct.pack('<I', 0x7109871a) + v2
    size = len(pair) + 8 + 16
    block = struct.pack('<Q', size) + pair + struct.pack('<Q', size) + b'APK Sig Block 42'
    new_eocd = eo[:16] + struct.pack('<I', cd_off + len(block)) + eo[20:]
    open(out, 'wb').write(contents + block + cdir + new_eocd)

def main_sign(src, out, kp, cp):
    key = serialization.load_pem_private_key(open(kp, 'rb').read(), None)
    cert = x509.load_pem_x509_certificate(open(cp, 'rb').read())
    z = zipfile.ZipFile(src)
    entries = []
    for i in z.infolist():
        if i.is_dir() or i.filename.startswith('META-INF/'): continue
        d = z.read(i)
        comp = not (i.filename == 'resources.arsc' or i.filename.endswith(('.png', '.jpg', '.so', '.mp3', '.ogg')))
        entries.append((i.filename, d, comp))
    entries.sort(key=lambda e: (e[0] != 'AndroidManifest.xml', e[0]))
    entries = v1_entries(entries, key, cert)
    tmp = out + '.tmp'
    write_aligned(entries, tmp)
    v2_sign(open(tmp, 'rb').read(), key, cert, out)
    import os; os.remove(tmp)
    print('signed', out)

if __name__ == '__main__':
    main_sign(*sys.argv[1:5])
