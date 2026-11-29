import os, time, socket, random, urllib3
import requests
from flask import Flask, request, jsonify, Response, send_file
from Crypto.Util.Padding import pad
from Crypto.Cipher import AES

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)


# ══════════════════════════════════════════════════════════════════════════
#  CORE ENGINE
# ══════════════════════════════════════════════════════════════════════════
xK, xV = b'Yg&tc%DEuh6%Zc^8', b'6oyZDr22E3ychjM%'

def EnV_VaRiAnT(n):
    d = []
    while True:
        b = n & 0x7F
        n >>= 7
        if n: b |= 0x80
        d.append(b)
        if not n: break
    return bytes(d)

def ProToBuF(Fields):
    p = bytearray()
    for f, v in Fields.items():
        if isinstance(v, bool):
            p.extend(EnV_VaRiAnT((f << 3) | 0)); p.extend(EnV_VaRiAnT(1 if v else 0))
        elif isinstance(v, int):
            p.extend(EnV_VaRiAnT((f << 3) | 0)); p.extend(EnV_VaRiAnT(v))
        elif isinstance(v, str):
            d = v.encode(); p.extend(EnV_VaRiAnT((f << 3) | 2))
            p.extend(EnV_VaRiAnT(len(d))); p.extend(d)
        elif isinstance(v, (bytes, bytearray)):
            d = bytes(v); p.extend(EnV_VaRiAnT((f << 3) | 2))
            p.extend(EnV_VaRiAnT(len(d))); p.extend(d)
    return bytes(p)

def Read_VaRiAnT(data, pos):
    result = 0; shift = 0
    while pos < len(data):
        b = data[pos]; pos += 1
        result |= (b & 0x7F) << shift
        if not (b & 0x80): break
        shift += 7
    return result, pos

def Parse_ProToBuF(data):
    fields = {}; pos = 0; n = len(data)
    while pos < n:
        try: key, pos = Read_VaRiAnT(data, pos)
        except: break
        fn = key >> 3; wt = key & 0x07
        try:
            if wt == 0: val, pos = Read_VaRiAnT(data, pos)
            elif wt == 2:
                ln, pos = Read_VaRiAnT(data, pos)
                val = data[pos:pos + ln]; pos += ln
            elif wt == 5: val = data[pos:pos + 4]; pos += 4
            elif wt == 1: val = data[pos:pos + 8]; pos += 8
            else: break
        except: break
        fields.setdefault(fn, []).append(val)
    return fields

def Ua():
    return random.choice(['4.0.18P6','4.0.19P7','4.0.20P1','4.1.0P3','4.1.5P2',
        '4.2.1P8','4.2.3P1','5.0.1B2','5.0.2P4','5.1.0P1','5.2.0B1',
        '5.2.5P3','5.3.0B1','5.3.2P2','5.4.0P1','5.4.3B2','5.5.0P1','5.5.2P3'])

def EnC_PacKeT(HeX, K, V):
    return AES.new(K, AES.MODE_CBC, V).encrypt(pad(bytes.fromhex(HeX), 16)).hex()

def EnC_Vr(N):
    H = []
    while True:
        b = N & 0x7F; N >>= 7
        if N: b |= 0x80
        H.append(b)
        if not N: break
    return bytes(H)

def CrEaTe_VarianT(fn, v): return EnC_Vr((fn << 3) | 0) + EnC_Vr(v)
def CrEaTe_LenGTh(fn, v):
    ev = v.encode() if isinstance(v, str) else v
    return EnC_Vr((fn << 3) | 2) + EnC_Vr(len(ev)) + ev

def CrEaTe_ProTo(fields):
    packet = bytearray()
    for f, v in fields.items():
        if isinstance(v, dict):
            packet.extend(CrEaTe_LenGTh(f, CrEaTe_ProTo(v)))
        elif isinstance(v, int): packet.extend(CrEaTe_VarianT(f, v))
        elif isinstance(v, (str, bytes)): packet.extend(CrEaTe_LenGTh(f, v))
        elif isinstance(v, list):
            for item in v:
                if isinstance(item, dict):
                    packet.extend(CrEaTe_LenGTh(f, CrEaTe_ProTo(item)))
    return packet

def DecodE_HeX(H):
    F = str(hex(H))[2:]
    return "0" + F if len(F) == 1 else F

def GeneRaTePk(Pk, N, K, V):
    PkEnc = EnC_PacKeT(Pk, K, V)
    _ = DecodE_HeX(int(len(PkEnc) // 2))
    if len(_) == 2: HeadEr = N + "000000"
    elif len(_) == 3: HeadEr = N + "00000"
    elif len(_) == 4: HeadEr = N + "0000"
    elif len(_) == 5: HeadEr = N + "000"
    else: HeadEr = N + "00000"
    return bytes.fromhex(HeadEr + _ + PkEnc)

def OpEnSq(K, V):
    fields = {1: 1, 2: {2: '011d', 3: 1, 4: 3, 5: 'ar',
        8: {1: 'IDC4', 2: 145, 3: "ME"}, 9: 1,
        10: '01030407090a0b12191a201d2729', 11: 1, 13: 1,
        14: {1: {6: 56}, 2: 731,
            3: '745d59541601024c01015f02020d0905030304570608570d57060d53540402025f5707545301060613050645775945454c18021c051e1a0306491a4760785c53477d735a53486073421b5d5841075642426f5c63610914084e1f005e721f6001467e0c51634263771f5f554642434556660104040f13050445636e74634379505365047256665e405459657766510f615a5250420d11084858416a0d7a470c720065655c5f5a0370584559584a457f43675f460c16024e477a4258430c6050417a45545c47786456597a7a7163545907714109160849667377607d0b4a07657c5c45045f5d784f5b5665096464065875620411050d4d7f7444766661406a6205545d5b5f74507e0b0b535c67580877607d0a1a0148761e795678487f7871465874697177534971666d5a7574677075550d17034503781a675e60787f4d406d7a625d57797d441b47057b026d1a685a0d1102044b0d60040d706067756547767d66777b7f46007346667e43065e5c780813074c5606764057727546596364037054674d590161467f73416209077108',
            4: 'w]ZP', 6: 11, 7: '140b7d71715b751011', 8: '1.126.8',
            9: 3, 10: 2,
            11: '0362625351363559382b505637416456324b796f566c6364724541566d46795954394b384445494d7a4b646d4b4231562f2b5a727775754a307847426c36712b38683863796b56447967524f4e3676493259347a646974684371364b73464d33724e534a4c4274594f3256565a5465786235484c324c39544a7652514c55374a525663696154544d46776e594e4b4c35353150336c5831475150635668615a77396251674b4d30395a4b6a2f4d675a38656d66757a6e4b356f5a6734367841626a7761363273366235636469637867386a6d4e4944594c383638686e756c3044316a4e445636444a4a69614758456154782b5450696c6f69476f58333638497234563266697a63783934436f5562735039765855683438356a626233356a717a5577504365554c55776374534574456d68426c3957453943524873422b76504a39704863323479517a70446c74644779536f6a6a4f573166433343413733374e617255546d734a70355431686b35635853307134557a6f7a6b75684b6d42423067354f4563634b627a68506c585943712f666a59767531624174504d766437486f4e6e39696e53767679796c6156386e315837636b7978384575626b5868414734565069425961556a75667a2b75675a474164356872324c3156615434613143485745702f6b446142364849434b756f705770706c703151373265463252744f62544957487775305a6753474659514266396f6e48744e7a5035336e72457072366f6c5349455354393839414f494858313471384d4a5763546d514267486d6c3456454c617354426d6f2b36764149525752783664617256692f345147566f4c785944593359477a366e513d3d'},
        19: 329, 21: '374f5219', 24: {1: 21}}}
    return GeneRaTePk(CrEaTe_ProTo(fields).hex(), '0515', K, V)

def Fixed_ChangeSquad(size, uid, K, V, region):
    fields = {1: 17, 2: {1: int(uid), 2: 1, 3: int(size-1), 4: 62,
        5: "\u001a", 8: 5, 13: 329}}
    packet = '0514' if region.lower() == "ind" else ('0519' if region.lower() == "bd" else "0515")
    return GeneRaTePk(CrEaTe_ProTo(fields).hex(), packet, K, V)

def Fixed_SendInvite(size, target_uid, K, V, region):
    fields = {1: 2, 2: {1: int(target_uid), 2: region.upper(), 4: int(size)}}
    packet = '0514' if region.lower() == "ind" else ('0519' if region.lower() == "bd" else "0515")
    return GeneRaTePk(CrEaTe_ProTo(fields).hex(), packet, K, V)

# ─── LOGIN ENGINE ───────────────────────────────────────────────────────
def PyL(access_token, open_id):
    P = {}
    P[3] = time.strftime("%Y-%m-%d %H:%M:%S"); P[4]="free fire"; P[5]=1; P[7]="1.132.9"
    P[8]="Android OS 14 / API-34 (UP1A.231005.007/V816.0.15.0.UNQMIXM)"
    P[9]="Handheld"; P[10]="Grameenphone"; P[11]="CarrierDataNetwork"
    P[12]=1666; P[13]=750; P[14]="352"; P[15]="ARM64 FP ASIMD AES | 2400 | 8"
    P[16]=5563; P[17]="Mali-G57 MC2"
    P[18]="OpenGL ES 3.2 v1.r32p1-01eac0.0a0b917d9265b4c01be9925306306139"
    P[19]="Google|9cc73f7a-91f6-40f6-87ec-5b67e597eb8c"; P[20]="59.152.5.188"
    P[21]="en"; P[22]=open_id; P[23]="8"; P[24]="Handheld"
    P[25]="Xiaomi 2312DRAABI"; P[26]="BD"; P[29]=access_token; P[30]=1
    P[41]="Grameenphone"; P[42]="Cellular"
    P[57]="7428b253defc164018c604a1ebbfebdf"
    P[60]=109685; P[61]=58294; P[62]=797; P[63]=18000; P[64]=58818; P[65]=109685
    P[66]=58818; P[67]=109685; P[73]=2
    P[74]="/data/app/~~cqQgpdMykLQEM3odipXatw==/com.dts.freefireth-G6e5yOt1dtuXG5Ambhj18g==/lib/arm64"
    P[76]=1
    P[77]="b8e0cd5e295eee42f5860d3c86e483dd|/data/app/~~cqQgpdMykLQEM3odipXatw==/com.dts.freefireth-G6e5yOt1dtuXG5Ambhj18g==/base.apk"
    P[78]=3; P[79]=2; P[81]="64"; P[83]="2019121229"; P[85]=3; P[86]="OpenGLES2"
    P[87]=4095; P[88]=8
    P[89]=b"FwQVTgUPX1UaUllDDwcWCRBpWAUOUgsvA1snWlBaO1kFYg=="
    P[90]="Dhaka"; P[91]="C"; P[92]=8043; P[93]="android"
    P[94]="KqsHT4XbSZhqerDNUhjbS3DxG/4+I62zQU2tZFJN91kBUICAlZ5yujshLKvjlk/KiShfKfis8EeB1PMhFHIodWPncZC4fCHYF3TcTwNj95aWY/S3"
    P[95]=111207; P[96]='{"cur_rate":[60,90,120],"support_etc2":false}'
    P[97]=1; P[98]=1; P[99]="4"; P[100]="4"; P[102]="GQ]        e"; P[103]=1
    P[104]=45174; P[105]=1
    P[106]="https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|a4332cb1c1a84e51dd77441e4856ed5a"
    P[107]="1.9393e7b8e53e8aeb"
    return AES.new(xK, AES.MODE_CBC, xV).encrypt(pad(ProToBuF(P), 16))

def Strip_MajorLogin_Prefix(body):
    if len(body) <= 64: return body
    try:
        if 8 in Parse_ProToBuF(body): return body
    except: pass
    try:
        if 8 in Parse_ProToBuF(body[64:]): return body[64:]
    except: pass
    return body[64:]

def GeT_AccEss(uid, password):
    url = "https://100067.connect.garena.com/api/v2/oauth/guest/token:grant"
    try:
        R = requests.post(url, headers={"User-Agent": Ua(), "Content-Type": "application/json; charset=utf-8"},
            json={"client_id": 100067,
                "client_secret": "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3",
                "client_type": 2, "device_id": "", "password": password,
                "response_type": "token", "uid": int(uid)},
            verify=False, timeout=15)
        if R.status_code not in (200, 201): return None
        J = R.json()
        if J.get("code") != 0: return None
        d = J.get("data", {})
        return {"access_token": d.get("access_token"), "open_id": d.get("open_id")}
    except: return None

def MajorLogin(Payload):
    url = "https://loginbp.ppmainecoonghj.com/MajorLogin"
    headers = {"User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*", "Accept-Encoding": "deflate, gzip",
        "X-GA-SV": str(int(time.time())), "Authorization": "Bearer ",
        "X-GA": "v1 1", "ReleaseVersion": "OB55",
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": "2018.4.12f1"}
    try:
        R = requests.post(url, headers=headers, data=Payload, verify=False, timeout=15)
        if R.status_code not in (200, 201) or not R.content: return None
        return R.content
    except: return None

def GeTLoginDaTa(client_url, payload, jwt):
    url = f"{client_url}/GetLoginData"
    headers = {"User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*", "Accept-Encoding": "deflate, gzip",
        "X-GA-SV": str(int(time.time())), "Authorization": f"Bearer {jwt}",
        "X-GA": "v1 1", "ReleaseVersion": "OB55",
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": "2018.4.12f1"}
    try:
        R = requests.post(url, headers=headers, data=payload, verify=False, timeout=15)
        if R.status_code != 200 or not R.content: return None
        return R.content
    except: return None

def _gv(fields, n):
    v = fields.get(n)
    if v is None: return None
    if isinstance(v, list): v = v[0]
    return v

def ExtractMajorLogin(ml_resp):
    body = Strip_MajorLogin_Prefix(ml_resp)
    f = Parse_ProToBuF(body)
    jwt_b = _gv(f, 8); url_b = _gv(f, 10); ts_v = _gv(f, 21)
    key_b = _gv(f, 22); iv_b = _gv(f, 23); acct_v = _gv(f, 1)
    jwt = jwt_b.decode() if isinstance(jwt_b, bytes) else jwt_b
    url = url_b.decode() if isinstance(url_b, bytes) else url_b
    ts = ts_v if isinstance(ts_v, int) else None
    acct = acct_v if isinstance(acct_v, int) else None
    if not jwt or not isinstance(key_b, bytes) or not isinstance(iv_b, bytes): return None
    return {"jwt": jwt, "url": url, "ts": ts, "key": key_b, "iv": iv_b, "account_id": acct}

def BuildAuthToken(uid, jwt_str, ts, key, iv, mode="chat"):
    ah = f"{int(uid):x}"
    if len(ah) > 16: raise ValueError("UID hex too long")
    ah = ah.zfill(16)
    enc = AES.new(key, AES.MODE_CBC, iv).encrypt(pad(jwt_str.encode(), 16)).hex()
    th = f"{int(ts):x}"
    if len(th) % 2: th = "0" + th
    tsz = f"{len(enc)//2:02x}"
    pad_ = "00000" if mode == "chat" else "0000000000000"
    return f"9015{ah}{th}{pad_}{tsz}{enc}"

def _TuneSock(s):
    s.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
    try:
        s.setsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPIDLE, 30)
        s.setsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPINTVL, 10)
        s.setsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPCNT, 3)
    except: pass

# ══════════════════════════════════════════════════════════════════════════
#  MAIN ROUTINE
# ══════════════════════════════════════════════════════════════════════════
BOT_UID = os.environ.get("BOT_UID", "8512531346").strip()
BOT_PASSWORD = os.environ.get("BOT_PASSWORD", "326661FC6C4F24B98F2B2F4EC09110BF2E1E2C8DB65183B2749192F70BAC3ED6").strip()

def run_squad_invite(target_uid, region="bd"):
    logs = []
    def log(msg, kind="info"):
        logs.append({"type": kind, "msg": msg})

    if not BOT_UID or not BOT_PASSWORD:
        return {"success": False, "error": "Server setup is incomplete. Add BOT_UID and BOT_PASSWORD in Render environment variables.", "logs": logs}
    log("Requesting OAuth token...")
    td = GeT_AccEss(BOT_UID, BOT_PASSWORD)
    if not td:
        return {"success": False, "error": "OAuth authentication failed", "logs": logs}
    access_token = td["access_token"]; open_id = td["open_id"]
    if not access_token or not open_id:
        return {"success": False, "error": "Missing token", "logs": logs}
    log("OAuth token received", "success")

    log("Authenticating with game server...")
    login_payload = PyL(access_token, open_id)
    ml = MajorLogin(login_payload)
    if not ml:
        return {"success": False, "error": "MajorLogin failed", "logs": logs}
    ad = ExtractMajorLogin(ml)
    if not ad:
        return {"success": False, "error": "MajorLogin parsing failed", "logs": logs}
    jwt = ad["jwt"]; ts = ad["ts"]; key = ad["key"]; iv = ad["iv"]
    url = ad["url"] or "https://clientbp.ppmainecoonghj.com"
    if not url.startswith(("http://", "https://")): url = "https://" + url
    account_id = ad["account_id"]
    log("MajorLogin successful", "success")

    log("Fetching session data...")
    ld = GeTLoginDaTa(url, login_payload, jwt)
    if not ld:
        return {"success": False, "error": "GetLoginData failed", "logs": logs}

    gl = Parse_ProToBuF(ld)
    def gv(n):
        v = gl.get(n)
        if v is None: return None
        if isinstance(v, list): v = v[0]
        return v
    def gs(n):
        v = gv(n)
        return v.decode() if isinstance(v, bytes) else v

    player_name = gs(4) or ""
    func_addr = gs(14); info_addr = gs(32)
    if not func_addr or not info_addr:
        return {"success": False, "error": "Missing IP:PORT", "logs": logs}
    ip_online, port_online = func_addr.split(":")
    if not account_id: account_id = gv(1) or gv(5) or 0

    log(f"Bot: {player_name or 'Unknown'} (UID: {account_id})", "info")
    log(f"Online server: {ip_online}:{port_online}", "info")

    auth_online = BuildAuthToken(account_id, jwt, ts, key, iv, mode="online")
    s = None
    try:
        s = socket.create_connection((ip_online, int(port_online)), timeout=15)
        s.settimeout(5.0); _TuneSock(s)
        s.sendall(bytes.fromhex(auth_online))
        log("Connected to game server", "success")
        time.sleep(0.5)

        log("Opening squad...")
        s.sendall(OpEnSq(key, iv)); time.sleep(0.7)
        log("Squad opened", "success")

        log("Setting squad size to 5...")
        s.sendall(Fixed_ChangeSquad(5, account_id, key, iv, region)); time.sleep(0.7)
        log("Squad size set to 5", "success")

        log(f"Sending invite to {target_uid}...")
        s.sendall(Fixed_SendInvite(5, target_uid, key, iv, region)); time.sleep(0.7)
        log(f"Invite sent to {target_uid}", "success")

        log("Waiting for target to join...")
        time.sleep(6)
        log("All operations completed successfully", "success")
        return {"success": True, "target_uid": target_uid,
                "bot_name": player_name or "Unknown", "bot_uid": str(account_id),
                "logs": logs}
    except Exception as e:
        return {"success": False, "error": str(e), "logs": logs}
    finally:
        if s: s.close()


# ══════════════════════════════════════════════════════════════════════════
#  WEB ROUTES
# ══════════════════════════════════════════════════════════════════════════
@app.route('/boss-image')
def boss_image():
    return send_file('BOSS_PROFILE.webp', mimetype='image/webp')

@app.route('/boss-music')
def boss_music():
    return send_file('BOSS_MUSIC.mp3', mimetype='audio/mpeg')

@app.route('/')
def index():
    return Response(INDEX_HTML, mimetype='text/html')

@app.route('/health')
def health():
    return jsonify({"status": "ok"}), 200

@app.route('/api/invite', methods=['POST'])
def api_invite():
    try:
        data = request.get_json() or {}
        target_uid = str(data.get('uid', '')).strip()
        region = str(data.get('region', 'bd')).lower()
        if region not in ('bd', 'ind', 'sg'):
            region = 'bd'
        if not target_uid or not target_uid.isdigit():
            return jsonify({'success': False, 'error': 'UID must contain only digits'}), 400
        result = run_squad_invite(target_uid, region)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ══════════════════════════════════════════════════════════════════════════
#  HTML (embedded)
# ══════════════════════════════════════════════════════════════════════════
INDEX_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>B O S S | Premium Squad Tool</title>
<style>
  *{margin:0;padding:0;box-sizing:border-box}
  body{font-family:'Segoe UI',system-ui,-apple-system,sans-serif;
    background:linear-gradient(135deg,#0a0e1a 0%,#111827 50%,#0a0e1a 100%);
    color:#e5e7eb;min-height:100vh;display:flex;align-items:center;
    justify-content:center;padding:20px}
  .container{width:100%;max-width:540px}
  .card{background:rgba(17,24,39,.8);border:1px solid rgba(96,165,250,.2);
    border-radius:16px;padding:32px;
    box-shadow:0 20px 60px rgba(0,0,0,.5),0 0 40px rgba(59,130,246,.1);
    backdrop-filter:blur(20px)}
  .brand{text-align:center;margin-bottom:24px}.boss-avatar{width:132px;height:132px;object-fit:cover;border-radius:50%;border:3px solid #d946ef;box-shadow:0 0 18px #a855f7,0 0 42px rgba(217,70,239,.35);display:block;margin:0 auto 16px}.music-box{display:flex;align-items:center;justify-content:center;gap:12px;margin:0 auto 22px;padding:11px 14px;border:1px solid rgba(192,132,252,.3);border-radius:12px;background:rgba(88,28,135,.18);max-width:310px}.music-btn{border:0;border-radius:999px;padding:9px 16px;color:#fff;font-weight:700;background:linear-gradient(135deg,#a855f7,#ec4899);cursor:pointer}.music-label{font-size:11px;color:#d8b4fe;letter-spacing:1px}
  .brand h1{font-size:24px;
    background:linear-gradient(135deg,#60a5fa,#a78bfa,#fbbf24);
    -webkit-background-clip:text;background-clip:text;
    -webkit-text-fill-color:transparent;font-weight:800;letter-spacing:1px}
  .brand .sub{font-size:12px;color:#6b7280;margin-top:4px;letter-spacing:2px}
  .brand .sub span{color:#fbbf24}
  .form-group{margin-bottom:16px}
  .form-group label{display:block;font-size:12px;color:#9ca3af;
    text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;font-weight:600}
  .input-wrap input{width:100%;padding:14px 16px;background:rgba(10,14,26,.8);
    border:1.5px solid rgba(96,165,250,.3);border-radius:10px;color:#fff;
    font-size:16px;outline:none;transition:all .2s;font-family:inherit}
  .input-wrap input:focus{border-color:#60a5fa;
    box-shadow:0 0 0 4px rgba(96,165,250,.15)}
  .input-wrap input::placeholder{color:#4b5563}
  .region-wrap{display:flex;gap:8px;margin-top:4px}
  .region-wrap select{width:100%;padding:12px 14px;background:rgba(10,14,26,.8);
    border:1.5px solid rgba(96,165,250,.3);border-radius:10px;color:#fff;
    font-size:14px;outline:none;cursor:pointer;font-family:inherit}
  .region-wrap select option{background:#111827;color:#fff}
  .btn{width:100%;padding:14px;border:none;border-radius:10px;
    background:linear-gradient(135deg,#3b82f6,#8b5cf6);color:#fff;
    font-size:15px;font-weight:700;cursor:pointer;transition:all .2s;
    letter-spacing:1px;text-transform:uppercase;display:flex;align-items:center;
    justify-content:center;gap:8px}
  .btn:hover:not(:disabled){transform:translateY(-1px);
    box-shadow:0 10px 30px rgba(96,165,250,.3)}
  .btn:disabled{opacity:.6;cursor:not-allowed}
  .spinner{width:16px;height:16px;border:2px solid rgba(255,255,255,.3);
    border-top-color:#fff;border-radius:50%;animation:spin .8s linear infinite;
    display:none}
  .loading .spinner{display:block}
  @keyframes spin{to{transform:rotate(360deg)}}
  .logs{margin-top:20px;background:rgba(10,14,26,.9);
    border:1px solid rgba(96,165,250,.15);border-radius:10px;padding:16px;
    max-height:300px;overflow-y:auto;font-family:'Consolas','Monaco',monospace;
    font-size:13px;line-height:1.7;display:none}
  .logs.show{display:block}
  .logs .line{margin-bottom:4px;word-break:break-word}
  .logs .info{color:#9ca3af}
  .logs .info::before{content:"▸ ";color:#60a5fa}
  .logs .success{color:#6ee7b7}
  .logs .success::before{content:"✓ ";color:#10b981}
  .logs .error{color:#f87171}
  .logs .error::before{content:"✗ ";color:#ef4444}
  .result{margin-top:20px;padding:16px;border-radius:10px;display:none;
    text-align:center}
  .result.show{display:block}
  .result.success{background:rgba(16,185,129,.1);
    border:1px solid rgba(16,185,129,.3);color:#6ee7b7}
  .result.error{background:rgba(239,68,68,.1);
    border:1px solid rgba(239,68,68,.3);color:#f87171}
  .result .title{font-weight:700;font-size:15px;margin-bottom:4px}
  .result .desc{font-size:13px;opacity:.85}
  .footer{text-align:center;margin-top:20px;font-size:11px;color:#4b5563;
    letter-spacing:1px}
  .footer span{color:#fbbf24}
  @media(max-width:480px){.card{padding:24px 20px}.brand h1{font-size:20px}}
</style>
</head>
<body>
<div class="container">
  <div class="card">
    <div class="brand">
      <img class="boss-avatar" src="/boss-image" alt="B O S S profile picture">
      <h1>B O S S</h1>
      <div class="sub">5-MAN SQUAD INVITER</div>
      <div class="sub">PREMIUM EXPERIENCE BY <span>B O S S</span></div>
    </div>
    <div class="music-box">
      <button type="button" class="music-btn" id="musicToggle">▶ PLAY MUSIC</button>
      <span class="music-label">B O S S • BACKGROUND MUSIC</span>
      <audio id="bossMusic" src="/boss-music" loop preload="auto"></audio>
    </div>
    <form id="form">
      <div class="form-group">
        <label for="uid">Target UID</label>
        <div class="input-wrap">
          <input type="text" id="uid" placeholder="Enter Free Fire UID"
            autocomplete="off" inputmode="numeric" pattern="[0-9]*" required>
        </div>
      </div>
      <div class="form-group">
        <label for="region">Region</label>
        <div class="region-wrap">
          <select id="region">
            <option value="bd" selected>Bangladesh (BD)</option>
            <option value="ind">India (IND)</option>
            <option value="sg">Singapore (SG)</option>
          </select>
        </div>
      </div>
      <button type="submit" class="btn" id="btn">
        <span class="spinner" id="spinner"></span>
        <span id="btn-text">Send Invite</span>
      </button>
    </form>
    <div class="logs" id="logs"></div>
    <div class="result" id="result"></div>
  </div>
  <div class="footer">◆ POWERED BY <span>B O S S</span> ◆</div>
</div>
<script>
const form=document.getElementById('form');
const uidInput=document.getElementById('uid');
const regionSel=document.getElementById('region');
const btn=document.getElementById('btn');
const btnText=document.getElementById('btn-text');
const logsEl=document.getElementById('logs');
const resultEl=document.getElementById('result');
const bossMusic=document.getElementById('bossMusic');
const musicToggle=document.getElementById('musicToggle');
musicToggle.addEventListener('click',async()=>{
  if(bossMusic.paused){try{await bossMusic.play();musicToggle.textContent='❚❚ PAUSE MUSIC';}catch(e){musicToggle.textContent='TAP TO PLAY MUSIC';}}
  else{bossMusic.pause();musicToggle.textContent='▶ PLAY MUSIC';}
});

function addLog(msg,type='info'){
  const d=document.createElement('div');
  d.className='line '+type; d.textContent=msg;
  logsEl.appendChild(d); logsEl.scrollTop=logsEl.scrollHeight;
}
function setLoading(l){
  btn.disabled=l;
  if(l){btn.classList.add('loading');btnText.textContent='Processing...';
    logsEl.classList.remove('show');logsEl.innerHTML='';
    resultEl.className='result';}
  else{btn.classList.remove('loading');btnText.textContent='Send Invite';}
}
form.addEventListener('submit',async(e)=>{
  e.preventDefault();
  const uid=uidInput.value.trim();
  if(!uid||!/^\d+$/.test(uid)){
    resultEl.className='result show error';
    resultEl.innerHTML='<div class="title">Invalid UID</div><div class="desc">UID must contain only digits</div>';
    return;
  }
  setLoading(true);
  logsEl.classList.add('show');
  addLog('Starting squad invite for '+uid+'...','info');
  try{
    const res=await fetch('/api/invite',{method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({uid,region:regionSel.value})});
    const data=await res.json();
    if(data.logs&&data.logs.length){
      logsEl.innerHTML=''; data.logs.forEach(l=>addLog(l.msg,l.type));
    }
    if(data.success){
      resultEl.className='result show success';
      resultEl.innerHTML=`<div class="title">✓ Invite Sent Successfully</div>
        <div class="desc">Target UID: ${data.target_uid}</div>`;
    }else{
      resultEl.className='result show error';
      resultEl.innerHTML=`<div class="title">✗ Operation Failed</div>
        <div class="desc">${data.error||'Unknown error'}</div>`;
    }
  }catch(err){
    addLog('Network error: '+err.message,'error');
    resultEl.className='result show error';
    resultEl.innerHTML=`<div class="title">✗ Request Failed</div>
      <div class="desc">${err.message}</div>`;
  }finally{setLoading(false);}
});
</script>
</body>
</html>"""


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)