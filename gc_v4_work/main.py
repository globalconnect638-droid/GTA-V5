from pathlib import Path
import json, sqlite3, asyncio, time, os, secrets, string
from contextlib import closing
from typing import Dict
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

BASE = Path(__file__).resolve().parent
DB = Path(os.environ.get('DATABASE_PATH', str(BASE / 'grand_city.db')))
DB.parent.mkdir(parents=True, exist_ok=True)
app = FastAPI(title='Grand City: Street Life API', version='3.0.0')
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_methods=['*'], allow_headers=['*'])

class SaveData(BaseModel):
    player_id: str = Field(min_length=3, max_length=100)
    cash: int = Field(ge=0, le=10_000_000)
    wanted: int = Field(ge=0, le=5)
    mission_done: bool = False
    heading: float = 0
    position: dict = Field(default_factory=dict)
    in_car: bool = False
    health: int = Field(default=100, ge=0, le=100)
    gadget_ammo: int = Field(default=8, ge=0, le=100)
    car_paint: int = Field(default=0, ge=0, le=4)

class ProfileData(BaseModel):
    player_id: str = Field(min_length=3, max_length=100)
    display_name: str = Field(min_length=1, max_length=18)

class RoomHub:
    def __init__(self):
        self.rooms: Dict[str, Dict[str, WebSocket]] = {}
        self.states: Dict[str, Dict[str, dict]] = {}
    async def join(self, room, player_id, ws):
        await ws.accept()
        self.rooms.setdefault(room, {})[player_id] = ws
        snapshot = list(self.states.setdefault(room, {}).values())
        await ws.send_json({'type':'snapshot','players':snapshot})
        await self.broadcast(room, {'type':'system','message':f'{player_id[:8]} joined the city.'}, exclude=player_id)
    async def leave(self, room, player_id):
        self.rooms.get(room, {}).pop(player_id, None)
        self.states.get(room, {}).pop(player_id, None)
        await self.broadcast(room, {'type':'leave','id':player_id})
        await self.broadcast(room, {'type':'system','message':f'{player_id[:8]} left the city.'})
        await self.broadcast(room, {'type':'roster','players':list(self.states.get(room,{}).values()),'count':self.count(room)})
        if room in self.rooms and not self.rooms[room]: self.rooms.pop(room, None)
        if room in self.states and not self.states[room]: self.states.pop(room, None)
    async def broadcast(self, room, data, exclude=None):
        dead=[]
        for pid, ws in list(self.rooms.get(room, {}).items()):
            if pid == exclude: continue
            try: await ws.send_json(data)
            except Exception: dead.append(pid)
        for pid in dead:
            self.rooms.get(room, {}).pop(pid, None)
            self.states.get(room, {}).pop(pid, None)
    def count(self, room): return len(self.rooms.get(room, {}))

hub = RoomHub()
# In-memory room directory: room codes are four characters and rooms are capped.
ROOMS = {}
ROOM_CAPACITY = 12
ROOM_ALPHABET = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'

def new_room_code():
    for _ in range(100):
        code = ''.join(secrets.choice(ROOM_ALPHABET) for _ in range(4))
        if code not in ROOMS:
            return code
    raise HTTPException(status_code=503, detail='Could not create a room. Please try again.')

class RoomCreateData(BaseModel):
    player_id: str = Field(min_length=3, max_length=100)
    display_name: str = Field(default='City Player', min_length=1, max_length=18)
    is_public: bool = False


def db():
    con = sqlite3.connect(DB); con.row_factory = sqlite3.Row; return con

@app.on_event('startup')
def init_db():
    with closing(db()) as con:
        con.execute('''CREATE TABLE IF NOT EXISTS saves (
            player_id TEXT PRIMARY KEY, cash INTEGER NOT NULL, wanted INTEGER NOT NULL,
            mission_done INTEGER NOT NULL, heading REAL NOT NULL, position TEXT NOT NULL,
            in_car INTEGER NOT NULL, updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)''')
        columns={r['name'] for r in con.execute('PRAGMA table_info(saves)').fetchall()}
        for name, definition in [('health','INTEGER NOT NULL DEFAULT 100'),('gadget_ammo','INTEGER NOT NULL DEFAULT 8'),('car_paint','INTEGER NOT NULL DEFAULT 0')]:
            if name not in columns: con.execute(f'ALTER TABLE saves ADD COLUMN {name} {definition}')
        con.execute('CREATE TABLE IF NOT EXISTS profiles (player_id TEXT PRIMARY KEY, display_name TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)')
        con.execute('CREATE TABLE IF NOT EXISTS rooms (code TEXT PRIMARY KEY, is_public INTEGER NOT NULL, host_id TEXT NOT NULL, host_name TEXT NOT NULL, host_key TEXT NOT NULL, created_at REAL NOT NULL)')
        con.commit()
        for row in con.execute('SELECT code,is_public,host_id,host_name,host_key,created_at FROM rooms').fetchall():
            ROOMS[row['code']] = {'public':bool(row['is_public']),'host':row['host_id'],'host_name':row['host_name'],'host_key':row['host_key'],'created':row['created_at']}

@app.get('/')
def home(): return FileResponse(BASE / 'index.html')

@app.get('/sw.js')
def service_worker(): return FileResponse(BASE / 'sw.js', media_type='application/javascript')

@app.get('/manifest.webmanifest')
def web_manifest(): return FileResponse(BASE / 'manifest.webmanifest', media_type='application/manifest+json')

@app.get('/icon-192.png')
def app_icon_192(): return FileResponse(BASE / 'icon-192.png', media_type='image/png')

@app.get('/icon-512.png')
def app_icon_512(): return FileResponse(BASE / 'icon-512.png', media_type='image/png')

@app.get('/api/health')
def health(): return {'status':'online','game':'Grand City: Street Life','backend':'Python + FastAPI + SQLite','multiplayer':'ready','rooms':len(hub.rooms)}

@app.get('/api/load/{player_id}')
def load(player_id: str):
    with closing(db()) as con: row=con.execute('SELECT * FROM saves WHERE player_id=?',(player_id,)).fetchone()
    if not row: return {'save':None}
    return {'save':{'cash':row['cash'],'wanted':row['wanted'],'mission_done':bool(row['mission_done']), 'heading':row['heading'],'position':json.loads(row['position']),'in_car':bool(row['in_car']),'health':row['health'],'gadget_ammo':row['gadget_ammo'],'car_paint':row['car_paint'],'updated_at':row['updated_at']}}

@app.post('/api/profile')
def profile(data: ProfileData):
    name=' '.join(data.display_name.split())[:18] or 'City Player'
    with closing(db()) as con:
        con.execute('INSERT INTO profiles(player_id,display_name) VALUES(?,?) ON CONFLICT(player_id) DO UPDATE SET display_name=excluded.display_name',(data.player_id,name))
        con.commit()
    return {'ok':True,'player_id':data.player_id,'display_name':name}

@app.post('/api/save')
def save(data: SaveData):
    with closing(db()) as con:
        con.execute('''INSERT INTO saves(player_id,cash,wanted,mission_done,heading,position,in_car,health,gadget_ammo,car_paint,updated_at)
        VALUES(?,?,?,?,?,?,?,?,?,?,CURRENT_TIMESTAMP) ON CONFLICT(player_id) DO UPDATE SET cash=excluded.cash,wanted=excluded.wanted,
        mission_done=excluded.mission_done,heading=excluded.heading,position=excluded.position,in_car=excluded.in_car,
        health=excluded.health,gadget_ammo=excluded.gadget_ammo,car_paint=excluded.car_paint,updated_at=CURRENT_TIMESTAMP''',
        (data.player_id,data.cash,data.wanted,int(data.mission_done),data.heading,json.dumps(data.position),int(data.in_car),data.health,data.gadget_ammo,data.car_paint))
        con.commit()
    return {'ok':True,'message':'Progress saved to Python database.'}

@app.get('/api/leaderboard')
def leaderboard():
    with closing(db()) as con: rows=con.execute('SELECT s.player_id,COALESCE(p.display_name,s.player_id) AS display_name,s.cash,s.mission_done,s.updated_at FROM saves s LEFT JOIN profiles p ON p.player_id=s.player_id ORDER BY s.cash DESC LIMIT 10').fetchall()
    return {'players':[dict(r) for r in rows]}

@app.post('/api/rooms/create')
def create_room(data: RoomCreateData):
    code = new_room_code()
    host_key = secrets.token_urlsafe(24)
    host_name = ' '.join(data.display_name.split())[:18] or 'City Player'
    created = time.time()
    ROOMS[code] = {'public': data.is_public, 'host': data.player_id, 'host_name': host_name, 'host_key': host_key, 'created': created}
    with closing(db()) as con:
        con.execute('INSERT INTO rooms(code,is_public,host_id,host_name,host_key,created_at) VALUES(?,?,?,?,?,?)',(code,int(data.is_public),data.player_id,host_name,host_key,created)); con.commit()
    return {'ok': True, 'code': code, 'public': data.is_public, 'capacity': ROOM_CAPACITY, 'host_key': host_key}

@app.get('/api/rooms/{room}/info')
def room_info(room: str):
    code = room.upper()
    meta = ROOMS.get(code)
    if not meta:
        raise HTTPException(status_code=404, detail='Room not found. Check the code or create a new room.')
    return {'room': code, 'public': meta['public'], 'players': hub.count(code),
            'capacity': ROOM_CAPACITY, 'host_name': meta['host_name']}

@app.get('/api/rooms/public')
def public_rooms():
    result=[]
    for code, meta in list(ROOMS.items()):
        if meta['public']:
            count=hub.count(code)
            if count < ROOM_CAPACITY:
                result.append({'code':code,'players':count,'capacity':ROOM_CAPACITY,'host_name':meta['host_name']})
    return {'rooms':result[:30]}

@app.get('/api/rooms/{room}/players')
def room_players(room: str): return {'room':room.upper(),'players':hub.count(room.upper())}

@app.get('/api/rooms/{room}/roster')
def room_roster(room: str):
    code=room.upper()
    if code!='CITY' and code not in ROOMS: raise HTTPException(status_code=404,detail='Room not found')
    players=[]
    for pid in hub.rooms.get(code,{}):
        state=hub.states.get(code,{}).get(pid,{})
        players.append({'id':pid,'name':state.get('name',pid[:10]),'car':bool(state.get('car',False))})
    return {'room':code,'players':players,'capacity':ROOM_CAPACITY}

@app.websocket('/ws/{room}/{player_id}')
async def multiplayer(ws: WebSocket, room: str, player_id: str):
    room=''.join(c for c in room[:32] if c.isalnum() or c in '-_').upper() or 'CITY'
    player_id=''.join(c for c in player_id[:100] if c.isalnum() or c in '-_') or 'guest'
    meta = ROOMS.get(room)
    if room != 'CITY' and not meta:
        await ws.accept(); await ws.send_json({'type':'error','message':'Room not found. Check the four-character code.'}); await ws.close(code=4404); return
    if meta and hub.count(room) >= ROOM_CAPACITY:
        await ws.accept(); await ws.send_json({'type':'error','message':'This room is full.'}); await ws.close(code=4409); return
    await hub.join(room,player_id,ws)
    last_chat_at = 0.0
    last_state_at = 0.0
    try:
        await ws.send_json({'type':'welcome','players':hub.count(room),'room':room,'capacity':ROOM_CAPACITY})
        await hub.broadcast(room, {'type':'roster','players':list(hub.states.get(room,{}).values()),'count':hub.count(room)})
        while True:
            data=await ws.receive_json()
            if not isinstance(data,dict): continue
            if data.get('type')=='state':
                now=time.monotonic()
                if now-last_state_at < .06: continue
                last_state_at=now
                safe={'type':'player','id':player_id,'name':str(data.get('name','City Player'))[:18], 'x':max(-125,min(125,float(data.get('x',0)))),'z':max(-125,min(125,float(data.get('z',0)))), 'heading':float(data.get('heading',0)), 'car':bool(data.get('car',False)), 'cash':max(0,min(10_000_000,int(data.get('cash',0)))), 'avatar':str(data.get('avatar','#36e0ff'))[:16]}
                hub.states.setdefault(room,{})[player_id]=safe
                await hub.broadcast(room,safe,exclude=player_id)
            elif data.get('type')=='chat':
                now=time.monotonic()
                if now-last_chat_at < 1.0: continue
                last_chat_at=now
                message=str(data.get('message',''))[:120]
                if message.strip(): await hub.broadcast(room,{'type':'chat','id':player_id,'name':str(data.get('name','City Player'))[:18],'message':message,'sent_at':int(time.time())})
            elif data.get('type')=='kick':
                meta=ROOMS.get(room)
                if meta and player_id==meta.get('host') and secrets.compare_digest(str(data.get('host_key','')),meta.get('host_key','')):
                    target=str(data.get('target',''))[:100]
                    target_ws=hub.rooms.get(room,{}).get(target)
                    if target_ws and target!=player_id:
                        try: await target_ws.send_json({'type':'kicked','message':'The room host removed you from this room.'}); await target_ws.close(code=4403)
                        except Exception: pass
    except WebSocketDisconnect: pass
    except Exception: pass
    finally: await hub.leave(room,player_id)

@app.get('/api/ai/police')
def police_ai(wanted: int = 1, distance: float = 30):
    wanted=max(0,min(5,wanted)); distance=max(0,min(1000,distance))
    return {'response':'pursue' if wanted and distance<120 else 'search' if wanted else 'patrol', 'aggression':round(.25+wanted*.15,2), 'search_radius':round(20+wanted*18,1)}

@app.get('/api/ai/traffic')
def traffic_ai(speed: float = 0):
    speed=max(0,min(60,speed))
    return {'density':'busy' if speed<12 else 'normal','caution':speed>24,'recommended_speed':min(22,max(8,30-speed*.25))}
