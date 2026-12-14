from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import json, secrets, threading, time, random, re, socket, os, logging

ROOT=Path(__file__).resolve().parent
LOCK=threading.RLock(); ROOMS={}; ROUND_SECONDS=60; BREAK_SECONDS=5
LEVELS={'Easy': ['apple', 'banana', 'fish', 'flower', 'house', 'tree', 'moon', 'sun', 'star', 'car', 'boat', 'chair', 'book', 'pencil', 'phone', 'football', 'pizza', 'cake', 'cat', 'dog', 'cloud', 'rain', 'balloon', 'kite', 'clock', 'cup', 'key', 'hat', 'heart', 'candle', 'door', 'umbrella', 'ice cream', 'carrot', 'egg', 'snowman', 'glasses', 'drum', 'shoe', 'leaf', 'orange', 'mango', 'grapes', 'lemon', 'pear', 'cherry', 'strawberry', 'coconut', 'tomato', 'potato', 'onion', 'corn', 'mushroom', 'bread', 'sandwich', 'spoon', 'fork', 'plate', 'bowl', 'bottle', 'basket', 'bucket', 'soap', 'toothbrush', 'comb', 'mirror', 'scissors', 'ruler', 'eraser', 'notebook', 'envelope', 'stamp', 'gift', 'ribbon', 'flag', 'bell', 'lamp', 'torch', 'ladder', 'bed', 'pillow', 'sofa', 'table', 'window', 'roof', 'fence', 'wheel', 'bus', 'truck', 'train', 'bicycle', 'helmet', 'sock', 'glove', 'scarf', 'watch', 'ring', 'coin', 'magnet', 'anchor', 'shell', 'crab', 'duck', 'hen', 'owl', 'butterfly', 'bee', 'ant', 'snail', 'rabbit', 'mouse', 'horse', 'cow', 'goat', 'sheep', 'pig', 'lion', 'tiger', 'bear', 'zebra', 'monkey', 'frog', 'turtle', 'shark', 'whale', 'dolphin', 'rainbow', 'mountain', 'island', 'beach', 'river', 'lake', 'pond', 'snow', 'raindrop', 'flame', 'cactus', 'acorn', 'pumpkin', 'popcorn', 'donut', 'cookie', 'candy', 'cheese', 'burger', 'fries', 'noodles', 'teapot', 'mug', 'jug', 'vase', 'ball', 'dice', 'racket', 'bat', 'trophy', 'medal', 'crown', 'mask', 'flute', 'trumpet', 'harmonica', 'camera', 'radio', 'television', 'laptop', 'computer', 'charger', 'plug', 'battery', 'fan', 'lock', 'suitcase', 'wallet', 'purse', 'tent', 'swing', 'slide', 'seesaw'], 'Moderate': ['helicopter', 'lighthouse', 'peacock', 'elephant', 'airplane', 'school bus', 'watermelon', 'pineapple', 'octopus', 'crocodile', 'spider web', 'guitar', 'robot', 'castle', 'bridge', 'treasure chest', 'traffic light', 'headphones', 'keyboard', 'washing machine', 'backpack', 'teddy bear', 'windmill', 'penguin', 'giraffe', 'volcano', 'waterfall', 'hot air balloon', 'fire truck', 'skateboard', 'shopping cart', 'stethoscope', 'binoculars', 'parachute', 'ferris wheel', 'birthday cake', 'train station', 'tree house', 'roller coaster', 'scuba diver', 'pirate ship', 'astronaut', 'firefighter', 'mermaid', 'construction crane', 'snow globe', 'cable car', 'vending machine', 'satellite dish', 'chess board', 'telescope', 'beehive', 'spinning top', 'submarine', 'space shuttle', 'haunted house', 'fishing boat', 'electric guitar', 'wind turbine', 'toy train', 'police car', 'ambulance', 'ice cream truck', 'delivery van', 'sailboat', 'speedboat', 'rowing boat', 'airship', 'rocket', 'space helmet', 'diving mask', 'life jacket', 'swimming pool', 'water slide', 'skipping rope', 'tennis racket', 'cricket bat', 'cricket wicket', 'basketball hoop', 'goal post', 'bowling pins', 'boxing gloves', 'ice skates', 'roller skates', 'surfboard', 'snowboard', 'ski poles', 'hockey stick', 'baseball glove', 'golf club', 'mini golf', 'picnic basket', 'campfire', 'sleeping bag', 'flashlight', 'compass', 'treasure map', 'garden hose', 'watering can', 'wheelbarrow', 'lawn mower', 'bird house', 'flower pot', 'garden gnome', 'scarecrow', 'apple tree', 'palm tree', 'banana tree', 'bamboo', 'lotus flower', 'sunflower', 'rose bouquet', 'mushroom house', 'rain boots', 'raincoat', 'winter coat', 'baseball cap', 'cowboy hat', 'chef hat', 'witch hat', 'party hat', 'sunglasses', 'wristwatch', 'alarm clock', 'wall clock', 'sand timer', 'desk lamp', 'ceiling fan', 'table fan', 'street lamp', 'doorbell', 'mailbox', 'fire hydrant', 'park bench', 'bus stop', 'zebra crossing', 'road sign', 'railway bridge', 'drawbridge', 'stone arch', 'igloo', 'log cabin', 'bird nest', 'spider', 'ladybug', 'dragonfly', 'grasshopper', 'seahorse', 'jellyfish', 'starfish', 'stingray', 'squid', 'lobster', 'sea turtle', 'polar bear', 'koala', 'kangaroo', 'camel', 'rhinoceros', 'hippopotamus', 'flamingo', 'ostrich', 'woodpecker', 'parrot', 'swan', 'eagle', 'bat animal', 'dinosaur', 'dragon', 'unicorn', 'centaur', 'ghost', 'skeleton', 'mummy', 'monster', 'puppet', 'marionette', 'toy robot', 'rubber duck', 'rocking horse', 'jack in the box', 'music box', 'piano', 'violin', 'saxophone', 'accordion', 'microphone', 'speaker', 'record player', 'film camera', 'video camera', 'tripod', 'joystick', 'game controller', 'remote control', 'calculator', 'printer', 'computer monitor', 'computer keyboard', 'computer mouse', 'usb drive', 'power bank', 'electric kettle', 'toaster', 'blender', 'microwave', 'refrigerator', 'oven', 'frying pan', 'pressure cooker', 'rolling pin', 'chopping board', 'measuring cup', 'tea strainer', 'salt shaker', 'pepper grinder', 'water dispenser', 'vacuum cleaner', 'ironing board', 'clothes hanger', 'sewing machine', 'safety pin', 'measuring tape', 'paint brush', 'paint roller', 'paint palette', 'easel', 'toolbox', 'screwdriver', 'hammer', 'wrench', 'pliers', 'hand saw', 'drill', 'traffic cone', 'hard hat', 'safety goggles', 'first aid kit', 'thermometer', 'syringe', 'bandage', 'wheelchair', 'walking stick', 'crutches', 'toothpaste', 'hair dryer', 'shaving razor', 'soap dispenser', 'shower head', 'bath tub', 'bathroom mirror', 'toilet paper', 'laundry basket', 'clothes rack', 'shoe rack', 'bookshelf', 'desk chair', 'bunk bed', 'baby stroller', 'shopping bag', 'school bag', 'lunch box', 'water bottle', 'pencil case', 'fountain pen', 'paper clip', 'stapler', 'hole punch', 'globe', 'magnifying glass', 'test tube', 'microscope', 'hourglass', 'abacus', 'jigsaw puzzle', 'rubik cube', 'dominoes', 'playing cards', 'chess knight', 'board game', 'dart board', 'yo yo', 'hula hoop', 'bubble wand', 'water gun', 'toy blocks', 'birthday candle', 'party popper', 'gift box', 'christmas tree', 'snowflake', 'gingerbread man', 'candy cane', 'jack o lantern', 'easter egg', 'diya lamp', 'paper lantern', 'paper boat', 'paper airplane', 'origami crane', 'fortune cookie', 'ice cream cone', 'waffle', 'pancake stack', 'sushi roll', 'hot dog', 'taco', 'burrito', 'pizza slice', 'cupcake', 'muffin', 'croissant', 'pretzel', 'bread loaf', 'cheese sandwich', 'fried egg', 'omelette', 'salad bowl', 'fruit basket', 'coconut drink', 'lemonade', 'milk carton', 'juice box', 'coffee mug', 'tea bag', 'soup bowl', 'chopsticks', 'ice cube tray', 'kitchen sink', 'picnic table', 'barbecue grill', 'fountain', 'well', 'water tower', 'clock tower', 'wind chime', 'bird feeder', 'dog house', 'cat tower', 'fish tank', 'rabbit hutch', 'horse saddle', 'dog collar', 'pet bowl', 'horse cart', 'rickshaw', 'auto rickshaw', 'tractor', 'bulldozer', 'excavator', 'dump truck', 'cement mixer', 'forklift', 'tow truck', 'garbage truck', 'double decker bus', 'tram', 'metro train', 'steam engine', 'railway signal', 'train tunnel', 'airport tower', 'boarding pass', 'luggage trolley', 'handcuffs', 'police badge', 'fire extinguisher', 'fire alarm', 'fire hose', 'rescue ring', 'ship anchor', 'ship wheel', 'oar', 'fishing rod', 'fishing net', 'sailing mast', 'surf wave', 'sand castle', 'beach ball', 'beach umbrella', 'deck chair', 'seashell necklace', 'water fountain', 'mountain cabin', 'rope bridge', 'ski lift', 'snow sled', 'snow shovel', 'ice fishing', 'snow angel', 'water lily', 'watering pot', 'garden rake', 'garden shovel', 'garden fork', 'flower bed', 'bird bath', 'honey jar', 'honeycomb', 'ant hill', 'snail shell', 'butterfly net', 'animal tracks', 'paw print', 'elephant trunk', 'giraffe neck', 'zebra stripes', 'peacock feather', 'bird cage', 'bird swing', 'squirrel', 'hedgehog', 'raccoon', 'otter', 'seal', 'walrus', 'meerkat', 'sloth', 'panda', 'red panda', 'chameleon', 'gecko', 'iguana', 'cobra', 'python snake', 'tortoise', 'alligator', 'puffer fish', 'clownfish', 'goldfish', 'swordfish', 'hammerhead shark', 'orca', 'blue whale', 'narwhal']}
def build_plan(n, previous=()):
    order=list(range(n)); random.shuffle(order)
    plan=[]
    cycles=max(2,(5+n-1)//n)
    for c in range(cycles):
        cycle_order=order[:] if c==0 else order[c%n:]+order[:c%n]
        for i in cycle_order:
            level='Easy' if c==0 else 'Moderate' if c==1 else 'Easy'
            plan.append({'player':i,'level':level,'cycle':c+1})
    used=set(); prev=set(previous)
    for t in plan:
        pool=LEVELS[t['level']]; options=[w for w in pool if w not in used and w not in prev] or [w for w in pool if w not in used]
        t['word']=random.choice(options); used.add(t['word'])
    return plan
def norm(s): return re.sub(r'[^a-z0-9]+','',s.lower())
BLOCKED = set(os.getenv("BLOCKED_WORDS", "fuck,shit,bitch,cunt,asshole,nigger,faggot,whore,slut").split(","))
def safe_name(name):
    return bool(re.fullmatch(r"[\w .-]{1,24}",name)) and not any(w in norm(name) for w in BLOCKED if w)
def event(r,kind,**kw):
    r['messages'].append({'id':r['mid'],'kind':kind,**kw}); r['mid']+=1
    r['messages']=r['messages'][-100:]
def player(name): return {'id':secrets.token_urlsafe(18),'name':name,'score':0,'connected':time.time()}
def public_id(p): return p['id'][:10]
def drawer(r): return r['players'][r['plan'][r['turn']]['player']] if 0<=r['turn']<len(r.get('plan',[])) else None
def start_turn(r):
    r['turn']+=1; r['drawing']=[]; r['guessed']=[]; r['revision']+=1
    if r['turn']>=len(r['plan']):
        r['phase']='finished'; r['deadline']=0; event(r,'system',text='Game over! Final rankings are ready.'); return
    r['word']=r['plan'][r['turn']]['word']; r['phase']='drawing'; r['deadline']=time.time()+ROUND_SECONDS
    event(r,'system',text=f"Round {r['turn']+1}: {drawer(r)['name']} is drawing.")
def finish_turn(r):
    if r['phase']!='drawing': return
    r['phase']='reveal'; r['deadline']=time.time()+BREAK_SECONDS
    event(r,'system',text=f"The word was: {r['word'].upper()}")
def advance(r):
    now=time.time()
    if r['phase']=='drawing' and now>=r['deadline']: finish_turn(r)
    if r['phase']=='reveal' and now>=r['deadline']: start_turn(r)
def state(r,p):
    advance(r); d=drawer(r); phase=r['phase']; is_drawer=bool(d and p['id']==d['id'] and phase=='drawing')
    word=r.get('word',''); reveal=phase=='reveal';
    return {'code':r['code'],'me':public_id(p),'host':public_id(r['players'][0]),'phase':phase,'players':[{'id':public_id(x),'name':x['name'],'score':x['score'],'online':time.time()-x['connected']<12,'guessed':x['id'] in r['guessed']} for x in r['players']], 'turn':r['turn']+1,'total':len(r.get('plan',[])), 'difficulty':r['plan'][r['turn']]['level'] if 0<=r['turn']<len(r.get('plan',[])) else '', 'cycle':r['plan'][r['turn']]['cycle'] if 0<=r['turn']<len(r.get('plan',[])) else 0,'drawer':public_id(d) if d and phase in ('drawing','reveal') else None,'word':word if is_drawer or reveal else None,'hint':' '.join('_'*len(w) for w in word.split()) if phase=='drawing' else '', 'lengths':[len(w) for w in word.split()] if phase=='drawing' else [],'remaining':max(0,round(r['deadline']-time.time()+.49)) if phase in ('drawing','reveal') else 0,'drawing':r['drawing'],'revision':r['revision'],'messages':r['messages'],'guessed':p['id'] in r['guessed'],'roundSeconds':ROUND_SECONDS}
def handle(data,action):
    if action in ('create','join'):
        name=str(data.get('name','')).strip()[:24]
        if not safe_name(name): raise ValueError('Choose a suitable player name (letters, numbers, spaces).')
        if action=='create':
            if len(ROOMS)>=int(os.getenv('MAX_ROOMS','200')): raise ValueError('Server busy. Try again later.')
            while True:
                code=''.join(secrets.choice('ABCDEFGHJKLMNPQRSTUVWXYZ23456789') for _ in range(5))
                if code not in ROOMS: break
            r={'code':code,'players':[],'phase':'lobby','turn':-1,'deadline':0,'word':'','words':[],'plan':[],'previous':[],'drawing':[],'guessed':[],'revision':0,'messages':[],'mid':1,'last':time.time()}; ROOMS[code]=r
        else:
            r=ROOMS.get(str(data.get('code','')).strip().upper())
            if not r: raise ValueError('Room not found. Check the room code.')
            if r['phase']!='lobby': raise ValueError('This game has already started.')
            if len(r['players'])>=10: raise ValueError('Room is full (maximum 10 players).')
            if any(x['name'].casefold()==name.casefold() for x in r['players']): raise ValueError('That name is already taken in this room.')
        p=player(name); r['players'].append(p); event(r,'system',text=f'{name} joined the room.'); return {'token':p['id'],'state':state(r,p)}
    r=ROOMS.get(str(data.get('code','')).upper());
    if not r: raise ValueError('Room no longer exists.')
    p=next((x for x in r['players'] if x['id']==data.get('token')),None)
    if not p: raise ValueError('Your session is invalid. Join again.')
    p['connected']=r['last']=time.time(); advance(r)
    host=p is r['players'][0]; d=drawer(r)
    if action=='start':
        if not host or r['phase']!='lobby': raise ValueError('Only the host can start the game.')
        if not 2<=len(r['players'])<=10: raise ValueError('You need 2–10 players.')
        r['plan']=build_plan(len(r['players']),r.get('previous',[])); r['previous']=[t['word'] for t in r['plan']]; r['turn']=-1; start_turn(r)
    elif action=='guess':
        if r['phase']!='drawing' or p is d or p['id'] in r['guessed']: raise ValueError('You cannot guess right now.')
        if data.get('revision')!=r['revision']: raise ValueError('This round has ended.')
        guess=str(data.get('guess','')).strip()[:80]
        if not guess: raise ValueError('Type a guess first.')
        if time.time()-p.get('last_guess',0)<.6: raise ValueError('Please slow down a little.')
        p['last_guess']=time.time()
        if norm(guess)==norm(r['word']):
            p['score']+=100; r['guessed'].append(p['id']); event(r,'correct',text=f"{p['name']} guessed correctly! +100 points")
            if len(r['guessed'])==len(r['players'])-1: finish_turn(r)
        else: return {'state':state(r,p),'incorrect':True}
    elif action in ('stroke','clear','undo'):
        if r['phase']!='drawing' or p is not d or data.get('revision')!=r['revision']: raise ValueError('Drawing is not available for this turn.')
        if action=='clear': r['drawing']=[]
        elif action=='undo':
            if r['drawing']:
                sid=r['drawing'][-1]['sid']; r['drawing']=[s for s in r['drawing'] if s['sid']!=sid]
        else:
            s=data.get('stroke',{}); pts=s.get('points',[]); color=s.get('color','#17253a'); width=s.get('width',5); sid=str(s.get('sid',''))[:40]
            if not isinstance(pts,list) or not 1<=len(pts)<=150 or not re.fullmatch(r'#[0-9a-fA-F]{6}',str(color)) or not isinstance(width,(int,float)) or not 1<=width<=35 or not sid: raise ValueError('Invalid stroke.')
            clean=[]
            for pt in pts:
                if not isinstance(pt,list) or len(pt)!=2 or not all(isinstance(a,(float,int)) and 0<=a<=1 for a in pt): raise ValueError('Invalid drawing coordinates.')
                clean.append(pt)
            if len(r['drawing'])<4000: r['drawing'].append({'sid':sid,'points':clean,'color':color,'width':width})
    elif action=='report':
        if r['phase'] not in ('drawing','reveal') or p is d or not d or data.get('revision')!=r['revision']: raise ValueError('No active drawing to report.')
        if p.get('reported_revision')==r['revision']: raise ValueError('Already reported.')
        p['reported_revision']=r['revision']
        logging.warning('DRAWING_REPORT %s',json.dumps({'room':r['code'],'revision':r['revision'],'artist':public_id(d),'reporter':public_id(p),'strokes':r['drawing']},separators=(',',':')))
        return {'ok':True}
    elif action=='rematch':
        if not host or r['phase']!='finished': raise ValueError('Only the host can restart after the game ends.')
        r['players']=[x for x in r['players'] if x is p or time.time()-x['connected']<20]
        for x in r['players']: x['score']=0
        r.update(phase='lobby',turn=-1,deadline=0,word='',plan=[],drawing=[],guessed=[],messages=[],revision=r['revision']+1); event(r,'system',text='New game lobby is ready.')
    elif action=='leave':
        if r['phase']=='lobby':
            r['players'].remove(p)
            if not r['players']: ROOMS.pop(r['code'],None)
            else: event(r,'system',text=f"{p['name']} left the room.")
        return {'ok':True}
    elif action!='state': raise ValueError('Unknown action.')
    return {'state':state(r,p)}
class Handler(BaseHTTPRequestHandler):
    def cors(self):
        origin=self.headers.get('Origin','')
        allowed=os.getenv('ALLOWED_ORIGINS','').split(',')
        if origin and (origin in allowed or '*' in allowed):
            self.send_header('Access-Control-Allow-Origin',origin if '*' not in allowed else '*')
            self.send_header('Vary','Origin')
    def do_OPTIONS(self):
        self.send_response(204); self.cors(); self.send_header('Access-Control-Allow-Methods','POST, OPTIONS'); self.send_header('Access-Control-Allow-Headers','Content-Type'); self.end_headers()
    def log_message(self,*args): pass
    def send_bytes(self,body,mime,status=200):
        self.send_response(status); self.cors(); self.send_header('Content-Type',mime); self.send_header('Content-Length',str(len(body))); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        path=self.path.split('?')[0]
        if path in ('/','/index.html'): self.send_bytes((ROOT/'index.html').read_bytes(),'text/html; charset=utf-8')
        elif path=='/config.js': self.send_bytes((ROOT/'config.js').read_bytes(),'application/javascript')
        elif path=='/health': self.send_bytes(b'OK','text/plain')
        else: self.send_bytes(b'Not found','text/plain',404)
    def do_POST(self):
        try:
            n=int(self.headers.get('Content-Length',0))
            if not 0<n<=150000: raise ValueError('Request too large.')
            data=json.loads(self.rfile.read(n)); action=self.path.removeprefix('/api/')
            with LOCK:
                now=time.time()
                for code in list(ROOMS):
                    if now-ROOMS[code]['last']>21600: del ROOMS[code]
                result=handle(data,action)
            self.send_bytes(json.dumps(result).encode(),'application/json')
        except (ValueError,TypeError,KeyError,AttributeError) as e: self.send_bytes(json.dumps({'error':str(e)}).encode(),'application/json',400)
        except (BrokenPipeError,ConnectionResetError): pass
if __name__=='__main__':
    port=int(os.environ.get('PORT','8000'))
    print(f'\nDRAW & GUESS is running!\nOn this computer: http://localhost:{port}')
    try:
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
            s.connect(('8.8.8.8',80)); print(f'On the same Wi-Fi: http://{s.getsockname()[0]}:{port}')
    except OSError: print('Find your computer IPv4 address with ipconfig for other devices.')
    print('Keep this window open while playing. Press Ctrl+C to stop.\n',flush=True)
    ThreadingHTTPServer(('0.0.0.0',port),Handler).serve_forever()
