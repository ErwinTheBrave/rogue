# SKILLS — source of truth

The skill registry lives in this document. **Edit the JS block below, then run `python sync_skills.py`** to push it into `rogue.html` (the script replaces the `const SKILLS={...};` block and aborts without writing if the result is not valid JS or a skill is missing required fields).

- **Dash (SHIFT)** is not a skill here — it is fixed, key-bound and tuned in code (`tryDash`).
- 5 slots are bound to keys **1–5**; the player learns skills as chest loot (slot assignment, levels and UI flow are documented in `info.md`).
- Each entry: `name` (display), `glyph` (icon char), `col` (HUD color), `cd` (cooldown seconds), `mp` (mana cost), `desc` (tooltip), `cast()` (effect; return `false` to refuse the cast without burning cooldown or mana).
- `skLvl('<id>')` multiplies effects per skill level — keep using it in `cast()` so level-ups work.
- Skill levels: `player.skillLv` (+20% effect per level); see `info.md` → Skills system.

## Registry (the only source — do not copy these values elsewhere)

<!--SKILLS_JS-->
const SKILLS={
  firanova:{name:'FIRE NOVA',glyph:'✹',col:'#ff9a4a',cd:9,mp:25,
    desc:'Burst of flame around you — damage + burn',
    cast(){
      const R=3.6,d=(26+player.level*2)*player.dmgMul*skLvl('firanova');
      sparkBurst(player.x,0.7,player.z,26,[1,0.55,0.15],5,1.2);
      let any=false;
      for(const e of enemies){
        if(e.state==='dead')continue;
        const dx=e.x-player.x,dz=e.z-player.z,dd=Math.hypot(dx,dz);
        if(dd>R)continue;any=true;
        damageEnemy(e,d*(1-0.35*dd/R),false,dx/Math.max(dd,0.001),dz/Math.max(dd,0.001));
        if(e.state!=='dead')e.burnT=3;
      }
      if(any){hitstop=0.05;shake=Math.min(shake+0.35,1);}
      sfx('cast');
    }},
  frostnova:{name:'FROST NOVA',glyph:'❆',col:'#7cd4ff',cd:12,mp:30,
    desc:'Chill everything nearby — heavy slow + light damage',
    cast(){
      const R=4.4,d=(14+player.level)*player.dmgMul*skLvl('frostnova');
      sparkBurst(player.x,0.7,player.z,30,[0.5,0.85,1],4,0.6);
      let any=false;
      for(const e of enemies){
        if(e.state==='dead')continue;
        const dx=e.x-player.x,dz=e.z-player.z,dd=Math.hypot(dx,dz);
        if(dd>R)continue;any=true;
        damageEnemy(e,d,false,dx/Math.max(dd,0.001),dz/Math.max(dd,0.001));
        if(e.state!=='dead')e.slowT=4;
      }
      if(any)shake=Math.min(shake+0.25,1);
      sfx('cast');
    }},
  mend:{name:'MEND',glyph:'✚',col:'#6dff8f',cd:18,mp:35,
    desc:'Restore 25% of max HP',
    cast(){
      const h=Math.round(player.maxhp*0.25*skLvl('mend'));
      player.hp=Math.min(player.maxhp,player.hp+h);
      for(let i=0;i<16;i++)
        addP(player.x+(rng()-0.5)*0.6,0.2+rng()*1.2,player.z+(rng()-0.5)*0.6,
          0,0.6+rng()*0.9,0,0.6,0.07,0.35,1,0.5,0.9,0.5,false);
      spawnDmgScreen('+'+h,'heal');
      sfx('gem');
    }},
  whirl:{name:'WHIRLWIND',glyph:'↻',col:'#e8c66a',cd:8,mp:20,
    desc:'360° strike — 1.8× melee damage all around',
    cast(){
      const R=2.6;let any=false;
      for(const e of enemies){
        if(e.state==='dead')continue;
        const dx=e.x-player.x,dz=e.z-player.z,dd=Math.hypot(dx,dz);
        if(dd>R)continue;any=true;
        const dmg=(player.baseDmg+Math.floor(rng()*(player.dmgAdd+1)))*1.8*player.dmgMul*skLvl('whirl');
        damageEnemy(e,dmg,false,dx/Math.max(dd,0.001),dz/Math.max(dd,0.001));
      }
      for(let i=0;i<18;i++){
        const a=rng()*Math.PI*2;
        addP(player.x+Math.cos(a)*0.6,0.4+rng()*0.8,player.z+Math.sin(a)*0.6,
          Math.cos(a)*3,0.4,Math.sin(a)*3,0.35,0.06,0.9,0.78,0.4,0.8,false);
      }
      if(any){hitstop=0.05;shake=Math.min(shake+0.4,1);}
      sfx('swing');
    }},
  chain:{name:'CHAIN LIGHTNING',glyph:'ϟ',col:'#c06aff',cd:11,mp:30,
    desc:'Arc between up to 4 enemies (needs a target)',
    cast(){
      let cur=null,best=10;
      for(const e of enemies){
        if(e.state==='dead')continue;
        const d=Math.hypot(e.x-player.x,e.z-player.z);
        if(d<best){best=d;cur=e;}
      }
      if(!cur)return false; // no target — don't burn the cooldown
      const hit=new Set();let dmg=(20+player.level*2)*player.dmgMul*skLvl('chain');
      for(let k=0;k<4&&cur;k++){
        hit.add(cur);
        damageEnemy(cur,dmg,false,0,0);
        sparkBurst(cur.x,cur.h*0.6,cur.z,10,[0.7,0.45,1],3,0.4);
        let nx=null,nd=5;
        for(const e of enemies){
          if(e.state==='dead'||hit.has(e))continue;
          const d=Math.hypot(e.x-cur.x,e.z-cur.z);
          if(d<nd){nd=d;nx=e;}
        }
        cur=nx;dmg*=0.75;
      }
      sfx('cast');sfx('hit');shake=Math.min(shake+0.25,1);
    }}
};
<!--/SKILLS_JS-->
