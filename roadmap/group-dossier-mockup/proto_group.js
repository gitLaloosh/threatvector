// PROTOTYPE (mockup only), round 2: the Group Analyzer tab, fights first. A corporation's or an alliance's dossier read the way the
// Pilot Dossier reads a pilot (zKillboard's kill pages, 200 a page; stop at 15 fights, a year back or 3 pages; Read older), its kills
// and losses grouped into fights (the dossier's rule: shared pilots of the group within 3 hours; a loss joins through its victim).
// Each fight shows when, where, the group's side (pilots and hull mix), who was with them and against them, and the result; it opens
// to the group's pilots by hull (→ Pilot Analyzer), their losses there (Fit › → Fit Analyzer) and Open in the Fleet tab (the fight's
// kills, as Intel opens them). "Fleets they bring": the recurring fleets, by main hull and size, each a filter. A Fights | Hulls
// switch keeps round 1's hull rows. An alliance's corporations: the busiest 8, then "Show N more corporations" (the System Analyzer's
// SA_CORPS_SHOWN). The mockup bar's "Where it opens from" as in round 1.
(() => {
  const css = `
  .gd-mk{display:flex; flex-wrap:wrap; gap:6px 10px; align-items:center; margin:0 0 12px; padding:8px 10px; border:1px dashed var(--amber); border-radius:6px; font:400 12px var(--sans); color:var(--text-dim);}
  .gd-mk b{color:var(--amber);} .gd-mk button{min-height:30px;} .gd-mk .n{margin-left:auto; font:400 11.5px var(--mono);}
  .gd-crumb{font:400 12.5px var(--sans); color:var(--text-dim); margin:2px 0 0;} .gd-crumb button{all:unset; cursor:pointer; color:var(--cyan); font:600 12.5px var(--sans);} .gd-crumb button:hover{text-decoration:underline;}
  .gd-line{display:flex; flex-wrap:wrap; align-items:baseline; gap:4px 12px; margin:10px 0 0; font:400 12.5px var(--sans); color:var(--text);}
  .gd-line > .k{font:600 var(--label-size) var(--sans); letter-spacing:var(--label-tracking); text-transform:uppercase; color:var(--text-dim); margin-right:2px;}
  .gd-line button.gd-lk{all:unset; cursor:pointer; color:var(--heading); font:600 12.5px var(--sans); min-height:24px;} .gd-line button.gd-lk:hover, .gd-line button.gd-lk:focus-visible{color:var(--cyan); text-decoration:underline;}
  .gd-line .c{font:400 12px var(--mono); color:var(--text-dim); margin-left:4px;}
  .gd-line .sa-cmore{padding:0; display:inline-flex;}
  .gd-fl{display:flex; flex-wrap:wrap; gap:6px; margin:10px 0 0; align-items:center;}
  .gd-fl > .k{font:600 var(--label-size) var(--sans); letter-spacing:var(--label-tracking); text-transform:uppercase; color:var(--text-dim); margin-right:4px;}
  .gd-fl button{display:inline-flex; align-items:center; gap:7px; min-height:30px; padding:3px 10px; border:1px solid var(--line); border-radius:6px; background:var(--panel-2); color:var(--text); font:600 12.5px var(--sans);}
  .gd-fl button i{width:8px; height:8px; border-radius:2px; flex:none;} .gd-fl button .c{font:400 11.5px var(--mono); color:var(--text-dim);}
  .gd-fl button[aria-pressed="true"]{border-color:var(--amber); color:var(--heading); background:rgba(217,154,60,0.10);}
  .gd-bar2{display:flex; flex-wrap:wrap; align-items:center; gap:8px 14px; margin:12px 0 4px;}
  .gd-x{display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1.15fr); gap:18px; padding:8px 0 4px;}
  .gd-x.f3{grid-template-columns:minmax(0,1.3fr) minmax(0,1fr) minmax(0,.7fr);}
  .gd-x .k{font:600 var(--label-size) var(--sans); letter-spacing:var(--label-tracking); text-transform:uppercase; color:var(--text-dim); margin-bottom:4px;}
  .gd-r{display:grid; align-items:center; gap:8px; min-height:30px; border-bottom:1px solid var(--line-soft); font:400 12.5px var(--sans);}
  .gd-p{grid-template-columns:minmax(0,1fr) auto auto;} .gd-l{grid-template-columns:52px minmax(0,1fr) auto auto;}
  .gd-r button.gd-pl, .gd-hp button.gd-pl, .gd-hgl button.gd-pl{all:unset; cursor:pointer; color:var(--heading); font:600 12.5px var(--sans); white-space:nowrap; overflow:hidden; text-overflow:ellipsis;}
  .gd-r button.gd-pl:hover, .gd-r button.gd-pl:focus-visible, .gd-hp button.gd-pl:hover, .gd-hp button.gd-pl:focus-visible, .gd-hgl button.gd-pl:hover, .gd-hgl button.gd-pl:focus-visible{color:var(--cyan); text-decoration:underline;}
  .gd-r .n{font:400 12px var(--mono); color:var(--text-dim); white-space:nowrap;} .gd-r .t{font:400 12px var(--mono); color:var(--text-dim);}
  .gd-r button.gd-fit{min-height:28px; padding:2px 10px; font:600 12px var(--sans); white-space:nowrap;}
  .gd-hp{padding:5px 0; border-bottom:1px solid var(--line-soft); font:400 12.5px var(--sans); line-height:1.7;}
  .gd-hp > b{color:var(--heading); margin-right:6px;} .gd-hp > .c{font:400 12px var(--mono); color:var(--text-dim); margin-right:8px;} .gd-hp .sep{color:var(--text-dim); margin:0 5px;}
  .gd-x .pdk-more{padding:6px 0 0;}
  .gd-go p{margin:6px 0 0; font:400 12px var(--sans); color:var(--text-dim);} .gd-go button{min-height:32px;}
  .gd-fcols, button.gd-frow{display:grid; grid-template-columns:96px 150px minmax(0,1.5fr) minmax(0,1fr) 128px; gap:12px; align-items:center;}
  .gd-fcols{padding:8px 0 6px 44px; font:600 var(--label-size) var(--sans); letter-spacing:var(--label-tracking); text-transform:uppercase; color:var(--text-dim); border-bottom:1px solid var(--line);}
  .gd-fcols .r{text-align:right;}
  button.gd-frow{all:unset; box-sizing:border-box; display:grid; grid-template-columns:96px 150px minmax(0,1.5fr) minmax(0,1fr) 128px; gap:12px; align-items:center; width:100%; padding:8px 8px 8px 44px; cursor:pointer; font:400 12.5px var(--sans); color:var(--text); min-height:52px;}
  button.gd-frow:hover{background:rgba(255,255,255,0.025);} .pd-rw.open button.gd-frow{background:rgba(217,154,60,0.06);}
  .gd-when b{display:block; color:var(--heading); font:600 12.5px var(--sans);} .gd-when small, .gd-res small, .gd-where small{display:block; color:var(--text-dim); font:400 11.5px var(--mono);}
  .gd-where{min-width:0; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;}
  .gd-side{min-width:0;} .gd-side .txt{display:block; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;} .gd-side .txt b{color:var(--heading);}
  .gd-mix{display:flex; gap:2px; height:6px; margin:0 0 5px; border-radius:2px; overflow:hidden; max-width:260px;} .gd-mix i{display:block; height:100%;}
  .gd-vs{min-width:0; color:var(--text-dim); font:400 12px var(--sans);} .gd-vs > span{display:block; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;} .gd-vs .tk{color:var(--text); margin-left:4px;}
  .gd-res{text-align:right; white-space:nowrap;} .gd-res b{color:var(--heading);} .gd-res b.bad{color:var(--danger);}
  .gd-tag{display:inline-block; margin-left:6px; padding:0 5px; border-radius:3px; font:600 10.5px var(--sans); color:var(--bg); vertical-align:1px;}
  .gd-cut{color:var(--amber); font:400 11.5px var(--sans);}
  .gd-ep{margin:0 0 14px; padding:12px 14px; border:1px solid var(--line); border-radius:8px; background:var(--panel-2);}
  .gd-ep h4{margin:0 0 4px; font:600 13px var(--sans); color:var(--heading);} .gd-ep p{margin:0 0 8px; font:400 12px var(--sans); color:var(--text-dim);}
  .gd-ep > div{display:grid; grid-template-columns:repeat(3, minmax(0,1fr)); gap:14px;}
  .gd-ep section{padding:10px; border:1px solid var(--line-soft); border-radius:6px; background:var(--panel); min-width:0;}
  .gd-ep .pa-org button.nm{all:unset; cursor:pointer; font:600 13px var(--sans); color:var(--heading); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; min-width:0; min-height:28px; display:inline-flex; align-items:center;}
  .gd-ep .pa-org button.nm:hover, .gd-ep .pa-org button.nm:focus-visible{color:var(--cyan); text-decoration:underline;}
  .gd-ep .sa-g{margin:0;} .gd-ep .gd-sa-open{all:unset; cursor:pointer; display:block; padding:6px 8px; color:var(--cyan); font:600 12px var(--sans); min-height:28px;} .gd-ep .gd-sa-open:hover{text-decoration:underline;}
  .gd-ep .sa-corp button{all:unset; cursor:pointer;} .gd-ep .sa-corp button:hover{color:var(--cyan); text-decoration:underline;}
  .gd-ep .gd-feed{display:flex; flex-wrap:wrap; align-items:center; gap:6px; font:400 12.5px var(--sans);}
  .gd-menu{position:fixed; z-index:60;}
  .gd-ico{width:20px; height:20px; border-radius:3px; background:#222b33; flex:none; vertical-align:-5px;}
  .gd-ico.l{width:28px; height:28px;}
  .gd-side .txt .h{display:inline-flex; align-items:center; gap:4px; margin-left:8px;} .gd-side .txt .h .gd-ico{vertical-align:0;}
  .gd-hg{border-bottom:1px solid var(--line-soft);}
  button.gd-hgb{all:unset; box-sizing:border-box; display:flex; align-items:center; gap:8px; width:100%; min-height:38px; padding:4px 4px; cursor:pointer; font:400 12.5px var(--sans); color:var(--text);}
  button.gd-hgb:hover, button.gd-hgb:focus-visible{background:rgba(255,255,255,.04);}
  button.gd-hgb > svg{color:var(--text-dim); flex:none; transition:transform .12s;} button.gd-hgb[aria-expanded="true"] > svg{transform:rotate(180deg);}
  button.gd-hgb b{color:var(--heading); font:600 12.5px var(--sans);} button.gd-hgb .cls{color:var(--text-dim); font:400 11.5px var(--sans);} button.gd-hgb .c{margin-left:auto; font:600 12px var(--mono); color:var(--heading);}
  button.gd-hgb .lost{font:400 11.5px var(--sans); color:var(--danger); margin-left:8px;}
  .gd-hgl{display:grid; grid-template-columns:repeat(auto-fill, minmax(150px, 1fr)); gap:2px 14px; padding:2px 4px 10px 52px;}
  .gd-hgl button.gd-pl{min-height:26px; display:block; box-sizing:border-box;}
  .gd-hall{all:unset; cursor:pointer; color:var(--cyan); font:600 11.5px var(--sans); margin-left:8px; text-transform:none; letter-spacing:0;} .gd-hall:hover{text-decoration:underline;}
  .gd-fl button .gd-ico{width:18px; height:18px; vertical-align:0;}
  .gd-vk{margin:12px 0 0;} .gd-vk > .k{font:600 var(--label-size) var(--sans); letter-spacing:var(--label-tracking); text-transform:uppercase; color:var(--text-dim); margin-bottom:4px;}
  .gd-vk .gd-vg{font:400 12px var(--sans); text-transform:none; letter-spacing:0;} .gd-vk .gd-vg .tk{color:var(--text);}
  .gd-vr{display:grid; grid-template-columns:260px minmax(0,1fr); gap:10px; align-items:start; padding:4px 0; border-bottom:1px solid var(--line-soft);}
  button.gd-vc{all:unset; box-sizing:border-box; cursor:pointer; display:flex; align-items:baseline; gap:8px; min-height:30px; padding:5px 8px; border-radius:6px; border:1px solid transparent;}
  button.gd-vc b{font:600 12.5px var(--sans); color:var(--heading);} button.gd-vc .c{margin-left:auto; font:400 11.5px var(--mono); color:var(--text-dim); white-space:nowrap;}
  button.gd-vc:hover, button.gd-vc:focus-visible{background:rgba(255,255,255,.04);} button.gd-vc[aria-pressed="true"]{border-color:var(--amber); background:rgba(217,154,60,0.10);}
  .gd-vh{display:flex; flex-wrap:wrap; gap:6px;}
  .gd-vh button{display:inline-flex; align-items:center; gap:6px; min-height:30px; padding:2px 9px 2px 4px; border:1px solid var(--line); border-radius:6px; background:var(--panel-2); color:var(--text); font:600 12px var(--sans);}
  .gd-vh button .c{font:400 11.5px var(--mono); color:var(--text-dim);} .gd-vh button .gd-ico{width:22px; height:22px; vertical-align:0;}
  .gd-vh button[aria-pressed="true"]{border-color:var(--amber); color:var(--heading); background:rgba(217,154,60,0.10);}
  .gd-vk .sa-cmore{padding:6px 0 0;}
  .pd-hull .nm .gd-ico{margin-right:8px;}
  @media (prefers-reduced-motion: reduce){ button.gd-hgb > svg{transition:none;} }
  /* round 7: layouts */
  .gd-mkl{display:inline-flex; flex-wrap:wrap; align-items:center; gap:4px; margin-left:6px;} .gd-mkl button{min-height:28px; padding:2px 8px; font-size:11.5px;} .gd-mkl button[aria-pressed="true"]{background:rgba(217,154,60,0.18); color:var(--heading);}
  button.gd-row{all:unset; box-sizing:border-box; cursor:pointer; display:flex; align-items:center; gap:8px; width:100%; min-height:30px; padding:3px 8px; border-radius:5px; border:1px solid transparent; font:400 12.5px var(--sans); color:var(--text);}
  button.gd-row:hover, button.gd-row:focus-visible{background:rgba(255,255,255,.045);} button.gd-row[aria-pressed="true"]{border-color:var(--amber); background:rgba(217,154,60,0.10);}
  button.gd-row .nm{flex:0 1 auto; min-width:0; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; color:var(--heading); font-weight:600;} button.gd-row .nm .sz{font:600 11px var(--sans); margin-left:2px;} button.gd-row .nm .tk{font:400 11.5px var(--mono); color:var(--text-dim);}
  button.gd-row .c{margin-left:auto; white-space:nowrap; font:400 11.5px var(--mono); color:var(--text-dim);} button.gd-row .c b{color:var(--heading); font-weight:600;}
  button.gd-row .ics{display:inline-flex; gap:2px; flex:none;} button.gd-row .ics .gd-ico{width:18px; height:18px;}
  .gd-sh{flex:1 1 40px; min-width:24px; max-width:90px; height:4px; border-radius:2px; background:var(--line-soft); overflow:hidden; margin-left:auto;} .gd-sh i{display:block; height:100%; background:var(--text-dim); opacity:.7;}
  button.gd-row .gd-sh + .c{margin-left:8px;}
  .gd-cr{display:flex; align-items:center; gap:2px;} .gd-cr > button.gd-row{flex:1; min-width:0;}
  button.gd-cx{all:unset; cursor:pointer; flex:none; width:24px; height:24px; display:inline-flex; align-items:center; justify-content:center; color:var(--text-dim); border-radius:3px;} button.gd-cx:hover{background:rgba(255,255,255,.07);} button.gd-cx[aria-expanded="true"] svg{transform:rotate(180deg);}
  .gd-hl{display:flex; flex-wrap:wrap; gap:5px; padding:3px 0 8px 32px;}
  .gd-hl button{display:inline-flex; align-items:center; gap:5px; min-height:26px; padding:1px 8px 1px 3px; border:1px solid var(--line); border-radius:5px; background:var(--panel-2); color:var(--text); font:600 11.5px var(--sans);}
  .gd-hl button .c{font:400 11px var(--mono); color:var(--text-dim);} .gd-hl button .gd-ico{width:18px; height:18px; vertical-align:0;} .gd-hl button[aria-pressed="true"]{border-color:var(--amber); background:rgba(217,154,60,0.10); color:var(--heading);}
  button.gd-more{all:unset; cursor:pointer; display:inline-block; margin:4px 8px; color:var(--cyan); font:600 12px var(--sans);} button.gd-more:hover{text-decoration:underline;}
  .gd-tools{display:flex; flex-wrap:wrap; align-items:center; gap:8px 14px; margin:12px 0 4px;}
  .gd-act{display:flex; flex-wrap:wrap; align-items:center; gap:6px; margin:6px 0 4px; font:400 12px var(--sans);}
  .gd-act > .k{font:600 var(--label-size) var(--sans); letter-spacing:var(--label-tracking); text-transform:uppercase; color:var(--text-dim); margin-right:2px;}
  button.gd-chip{display:inline-flex; align-items:center; gap:6px; min-height:26px; padding:1px 6px 1px 10px; border:1px solid var(--amber); border-radius:13px; background:rgba(217,154,60,0.10); color:var(--heading); font:600 12px var(--sans);} button.gd-chip span{font-size:14px; color:var(--text-dim);}
  button.gd-clr{all:unset; cursor:pointer; color:var(--cyan); font:600 12px var(--sans); margin-left:4px;} button.gd-clr:hover{text-decoration:underline;}
  .gdl-a{display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1.25fr); gap:14px; margin:12px 0 0;}
  .gdl-a > section, .gdl-d{padding:8px 10px; border:1px solid var(--line); border-radius:8px; background:var(--panel-2); min-width:0;}
  .gdl-a h4{margin:0 0 4px 8px; font:600 var(--label-size) var(--sans); letter-spacing:var(--label-tracking); text-transform:uppercase; color:var(--text-dim);} .gdl-a h4 .pd-dim{text-transform:none; letter-spacing:0; font:400 11.5px var(--sans); margin-left:6px;} .gdl-a h4 .tk{color:var(--text);}
  .gdl-rail button.gd-row .ics, .gdl-rail button.gd-row .gd-sh{display:none;}
  .gdl-b{display:grid; grid-template-columns:290px minmax(0,1fr); gap:18px; margin-top:10px; align-items:start;}
  .gdl-rail{position:sticky; top:8px; min-width:0; border-right:1px solid var(--line-soft); padding-right:12px;}
  button.gdl-rtog{display:none;}
  .gdl-rs{border-bottom:1px solid var(--line-soft); padding:4px 0;}
  button.gdl-rh{all:unset; cursor:pointer; display:flex; align-items:center; gap:6px; width:100%; min-height:30px; font:600 var(--label-size) var(--sans); letter-spacing:var(--label-tracking); text-transform:uppercase; color:var(--text-dim);} button.gdl-rh svg{transition:transform .12s;} button.gdl-rh[aria-expanded="true"] svg{transform:rotate(180deg);}
  .gdl-rb{padding:2px 0 6px;} .gdl-rb .gd-tools{margin:2px 0 6px;} .gdl-rb .gd-hl{padding-left:26px;} .gd-mostly{font:400 11.5px var(--sans); margin:0 0 4px 8px;} .gd-mostly .tk{color:var(--text);}
  .gdl-main{min-width:0;} .gdl-main > .gd-act{margin-top:0;} .gdl-main > p.gd-read{margin-top:0;}
  .gdl-b .gd-fcols, .gdl-b button.gd-frow{grid-template-columns:86px 120px minmax(0,1.5fr) minmax(0,1fr) 112px;}
  p.gd-read{margin:12px 0 2px; font:400 14px/1.9 var(--sans); color:var(--text);} p.gd-read .tk{color:var(--heading);}
  p.gd-read button{display:inline-flex; align-items:center; gap:5px; min-height:26px; padding:0 8px 0 3px; border:1px solid var(--line); border-radius:5px; background:var(--panel-2); color:var(--heading); font:600 13.5px var(--sans); vertical-align:1px;} p.gd-read button[aria-pressed="true"]{border-color:var(--amber); background:rgba(217,154,60,0.10);}
  button.gd-dd{display:inline-flex; align-items:center; gap:6px; min-height:30px; padding:2px 8px 2px 10px; font:400 12px var(--sans); color:var(--text-dim);} button.gd-dd b{color:var(--heading); font-weight:600;} button.gd-dd[aria-expanded="true"]{border-color:var(--amber);} button.gd-dd[aria-expanded="true"] svg{transform:rotate(180deg);}
  .gd-ddp{margin:4px 0 6px; padding:8px; border:1px solid var(--line); border-radius:8px; background:var(--panel-2);}
  .gd-cols3{display:grid; grid-template-columns:repeat(3, minmax(0,1fr)); gap:2px 12px;} .gd-cols2{display:grid; grid-template-columns:repeat(2, minmax(0,1fr)); gap:2px 16px;} .gd-cols2 .gd-hl{padding-left:8px;}
  .gdl-d{margin:12px 0 0; overflow-x:auto;}
  table.gd-mx{border-collapse:collapse; width:100%; font:400 12px var(--sans);}
  table.gd-mx th, table.gd-mx td{padding:2px 3px; border-bottom:1px solid var(--line-soft); text-align:center;} table.gd-mx tbody th{text-align:left; width:270px; min-width:230px;} table.gd-mx th.lh{text-align:left; font:400 11.5px var(--sans); vertical-align:bottom;}
  button.gd-colh{all:unset; cursor:pointer; display:flex; flex-direction:column; align-items:center; gap:2px; padding:4px 4px; border-radius:5px; border:1px solid transparent; min-width:64px;} button.gd-colh span{font:600 11px var(--sans); color:var(--heading); max-width:90px; line-height:1.2;} button.gd-colh b{font:400 11px var(--mono); color:var(--text-dim);}
  button.gd-colh:hover{background:rgba(255,255,255,.045);} button.gd-colh[aria-pressed="true"]{border-color:var(--amber); background:rgba(217,154,60,0.10);}
  button.gd-cell{all:unset; box-sizing:border-box; cursor:pointer; display:block; width:100%; min-width:44px; min-height:28px; line-height:28px; border-radius:4px; background:rgba(85,190,230,var(--h)); color:var(--heading); font:600 12px var(--mono);} button.gd-cell:hover{outline:1px solid var(--cyan);} button.gd-cell.on{outline:2px solid var(--amber);}
  table.gd-mx td.z{color:var(--line); }
  .gd-mxf{display:flex; flex-wrap:wrap; align-items:center; gap:4px 10px; font:400 11.5px var(--sans); margin:4px 0 0;} .gd-mxf .tk{color:var(--text);}
  .gd-snap{margin:16px 0 0; padding:12px 14px 4px; border:1px solid var(--line); border-radius:8px; background:var(--panel-2);}
  .gd-snap .pd-foot{margin:0; padding:0; border:none; display:grid; grid-template-columns:auto minmax(0,1fr); gap:10px 28px;}
  .gd-snap .pd-foot > div:last-child{grid-column:1 / -1;}
  .gdl-rail .gd-acorps button.gd-row .gd-sh{display:none;}
  .gd-id{display:flex; flex-wrap:wrap; align-items:center; gap:6px 18px; padding:10px 12px; border:1px solid var(--line); border-radius:8px; background:var(--panel-2); font:400 12.5px var(--sans); color:var(--text-dim);}
  .gd-id .pa-org{flex:none;} .gd-id .f b{color:var(--heading); font:600 12.5px var(--mono);} .gd-id > a{margin-left:auto;}
  .gd-mini{display:inline-block; width:46px; height:6px; margin:0 6px 0 4px; border-radius:2px; background:var(--line); overflow:hidden; vertical-align:1px;} .gd-mini i{display:block; height:100%;}
  .pa-top.gd-noaff .gd-snap{margin-top:12px;}
  .gd-snap:has(.gd-id){padding:0; border:none; background:none;}
  .gd-id2{flex-basis:100%; margin:4px -12px -10px; padding:10px 12px; border-top:1px solid var(--line-soft);}
  .gd-id2 .pd-foot{margin:0; padding:0; border:none; display:grid; grid-template-columns:auto minmax(0,1fr) minmax(0,1.2fr); gap:8px 32px; align-items:start;}
  .gd-snap .gd-id2 .pd-foot > div:last-child{grid-column:auto;}
  .gd-id2 .pd-hours{height:24px;} .gd-id2 .pd-foot .k{margin-bottom:3px;}
  .gd-acorps{margin:4px 0 0;} .gd-acorps button.gd-row{min-height:26px; padding:2px 4px;}
  @media (max-width: 1240px){ .gdl-b{grid-template-columns:240px minmax(0,1fr);} }
  @media (max-width: 900px){
    .gdl-a{grid-template-columns:minmax(0,1fr);} button.gd-row, button.gd-cx, .gd-hl button, p.gd-read button, button.gd-dd, button.gd-chip, button.gd-more, button.gd-clr{min-height:44px;} button.gd-cx{width:44px;}
    .gdl-b{grid-template-columns:minmax(0,1fr); gap:8px;} .gdl-rail{position:static; border-right:none; padding-right:0;}
    button.gdl-rtog{display:inline-flex; align-items:center; gap:8px; min-height:44px; padding:0 14px; font:600 13px var(--sans);} button.gdl-rtog[aria-expanded="true"] svg{transform:rotate(180deg);}
    .gdl-b:not(.rail-open) .gdl-rin{display:none;} .gdl-b .gd-fcols{display:none;} .gdl-b button.gd-frow{grid-template-columns:minmax(0,1fr) auto;}
    .gd-cols3, .gd-cols2{grid-template-columns:minmax(0,1fr);}
    table.gd-mx tbody th{min-width:140px; width:140px; position:sticky; left:0; background:var(--panel-2); z-index:1;} table.gd-mx thead th.lh{position:sticky; left:0; background:var(--panel-2); z-index:1;} table.gd-mx .gd-sh{display:none;} button.gd-cell{min-height:44px; line-height:44px;} button.gdl-rh{min-height:44px;}
  }
  @media (prefers-reduced-motion: reduce){ button.gdl-rh svg{transition:none;} }
  @media (max-width: 900px){
    .gd-x, .gd-x.f3{grid-template-columns:minmax(0,1fr);} .gd-ep > div{grid-template-columns:minmax(0,1fr);}
    .gd-r{min-height:44px;} .gd-r button.gd-fit{min-height:40px;} .gd-line button.gd-lk, .gd-crumb button, .gd-hp button.gd-pl{min-height:44px; display:inline-flex; align-items:center;}
    .gd-fl button{min-height:44px;} .gd-go button{min-height:44px;}
    .gd-vr{grid-template-columns:minmax(0,1fr); gap:4px;}
    .gd-id2 .pd-foot{grid-template-columns:minmax(0,1fr);} .gd-snap .gd-id2 .pd-foot > div:last-child{grid-column:1 / -1;} button.gd-vc, .gd-vh button{min-height:44px;}
    .gd-l{grid-template-columns:44px minmax(0,1fr) auto auto; gap:6px;} .gd-l .gd-lw{white-space:normal;}
    .gd-fcols{display:none;}
    button.gd-frow{grid-template-columns:minmax(0,1fr) auto; grid-template-areas:"w r" "p p" "s s" "v v"; row-gap:4px; padding-left:50px;}
    .gd-when{grid-area:w;} .gd-res{grid-area:r;} .gd-where{grid-area:p;} .gd-side{grid-area:s;} .gd-vs{grid-area:v;}
    .gd-when b{display:inline; margin-right:6px;} .gd-when small{display:inline;}
    button.gd-hgb{min-height:44px;} .gd-hgl{grid-template-columns:minmax(0,1fr) minmax(0,1fr); padding-left:30px;} .gd-hgl button.gd-pl{min-height:44px; display:flex; align-items:center;}
    .gd-side .txt{white-space:normal;}
  }`;
  document.head.insertAdjacentHTML('beforeend', `<style>${css}</style>`);
  CARD_NAMES.gdossier = 'Group dossier';
  CARD_INFO.gdossier = [
    'What a corporation or alliance does, from its newest kills and losses on zKillboard, fight by fight: when, where, how many of them in what, who was with them and against them, and how it went.',
    '[Fights] Kills that share 2 of the group’s pilots within 3 hours are one fight (1 when a kill had only 1 or 2 of them); a loss joins the fight its pilot was in, and losses to the same enemies join each other. A pilot alone on two kills an hour apart is one fight: a roam.',
    '[Fleets they bring] Fights sorted by their main hull (logistics, interdictors, command ships and scouts left out) and size. Press one to show only those fights.',
    '[Pilots and fits] A fight opens to the group’s pilots by hull (a name opens them in the Pilot Analyzer), their losses there (Fit opens that fit in the Fit Analyzer) and Open in the Fleet tab, which looks at every pilot on the fight’s kills.',
    '[What they kill] The ships they killed in every fight read: a line per class (how many, the ISK) with its hulls beside it, the busiest first; then the groups they killed most. Press a class or a hull to show only fights with those kills.',
    '[Capsules] Pod kills and pod losses are left out of every count unless Count capsules is on; the number beside it says how many were read.',
    '[How far back] As the Pilot Dossier: until 15 fights, a year back or 3 pages of 200 kills, whichever comes first; Read older reads the next page.'];

  // ---- the tab ----
  const btn = document.createElement('button'); btn.type = 'button'; btn.className = 'tab-btn'; btn.id = 'tabBtnGroup'; btn.textContent = 'Group Analyzer';
  document.getElementById('tabBtnPilot').before(btn);
  const panel = document.createElement('div'); panel.id = 'tabGroup'; panel.className = 'tab-panel'; panel.style.display = 'none';
  panel.innerHTML = `<section class="panel">
    <div class="gd-mk" id="gdMk"><b>MOCKUP · ROUND 9</b><span>Fights first, made-up groups.</span><button type="button" data-mk-open="alliance:99300001">Mockup Raiders (alliance, 40 corporations)</button><button type="button" data-mk-open="corporation:98300013">A small corporation</button><button type="button" id="gdEpBtn" aria-expanded="false">Where it opens from</button><span class="gd-mkl" role="group" aria-label="Layout">Layout <button type="button" data-mk-layout="6">Round 6</button><button type="button" data-mk-layout="A">A · side by side</button><button type="button" data-mk-layout="B">B · filter column</button><button type="button" data-mk-layout="C">C · one line + menus</button><button type="button" data-mk-layout="D">D · who kills what</button><button type="button" data-mk-layout="E">E · B + one line</button><button type="button" data-mk-layout="F">F · E, snapshot up top</button><button type="button" data-mk-layout="G">G · E, corporations in the column</button><button type="button" data-mk-layout="H">H · G, facts in one strip</button><button type="button" data-mk-layout="I">I · H + activity row</button></span><span class="n" id="gdMkN"></span></div>
    <div class="gd-ep" id="gdEp" hidden></div>
    <div class="pa-top"><div class="pa-main">
      <h2>Group Analyzer</h2>
      <p class="sub">Enter a corporation or an alliance: its name or zKillboard link. Shows how the group fights: when, where, in what and with whom; open a fight for its pilots and their fits.</p>
      <div class="row"><input type="text" id="groupName" placeholder="Corporation or alliance name, or zKillboard link"><button id="groupBtn">Analyze Group</button></div>
      <div class="status" id="groupStatus"></div>
      <div class="gd-crumb" id="gdCrumb" hidden></div>
      <div class="gd-snap" id="gdSnap" hidden></div>
    </div><aside class="pa-aff" id="groupAff" hidden></aside></div>
    <div class="card pd-card" id="groupDossier" hidden></div>
  </section>`;
  document.getElementById('tabPilot').before(panel);
  TAB_PANELS.splice(TAB_PANELS.indexOf('pilot'), 0, 'group');
  TM_IDS.splice(TM_IDS.indexOf('tabBtnPilot'), 0, 'tabBtnGroup'); TM_SHORT.tabBtnGroup = 'Group';
  btn.addEventListener('click', () => switchTab('group'));
  tmLayout();

  // ---- reading ----
  const NOT_MAIN = new Set([832, 541, 540, 830, 893]);   // logistics, interdictors, command ships, covert ops, EAS: never a fleet's "main hull"
  const G = window.__GD = {g: null, parent: null, d: null, layout: 'I', railOpen: false, railShut: new Set(), vkOpen: new Set(), dd: null, allTypes: false, pods: false, podIds: new Set(), view: 'fights', mode: 'all', fleet: null, open: null, allHulls: false, allCorps: false, shownF: 15, hg: new Set(), shownP: {}, shownL: {}, pages: 0, kills: [], losses: [], gen: 0, busy: false};
  const path = (g) => `${g.kind === 'alliance' ? 'allianceID' : 'corporationID'}/${g.id}`;
  const isMember = (g, a) => !!a && !!a.character_id && (g.kind === 'alliance' ? a.alliance_id : a.corporation_id) === g.id;
  async function esiJson(url){ const r = await esiFetch(url, undefined, 'orgs'); if(!r.ok) throw new Error(`status ${r.status}`); return r.json(); }
  async function resolve(q){
    q = q.trim();
    const link = /zkillboard\.com\/(alliance|corporation)\/(\d+)/i.exec(q);
    if(link) return {kind: link[1].toLowerCase(), id: Number(link[2])};
    const r = await esiFetch(`${ESI}/universe/ids/?datasource=tranquility`, {method: 'POST', body: JSON.stringify([q]), headers: {'content-type': 'application/json'}}, 'ids');
    const j = await r.json();
    if(j.alliances && j.alliances[0]) return {kind: 'alliance', id: j.alliances[0].id};
    if(j.corporations && j.corporations[0]) return {kind: 'corporation', id: j.corporations[0].id};
    return null;
  }
  async function readPage(g, n){
    const {data} = await zkbCachedJson(`${ZKB}/kills/${path(g)}/${n > 1 ? `page/${n}/` : ''}`, false, 'group kills lookup', 'array', {who: 'Group Analyzer'});
    return data;
  }
  async function openGroup(g, from){
    const gen = ++G.gen, st = document.getElementById('groupStatus');
    switchTab('group');
    Object.assign(G, {g, d: null, open: null, fleet: null, vclass: null, vhull: null, allVk: false, allTypes: false, vkOpen: new Set(), dd: null, hg: new Set(), allHulls: false, allCorps: false, shownF: PD_FIGHTS, shownP: {}, shownL: {}, pages: 0, kills: [], losses: [], mode: 'all'});
    if(from !== undefined) G.parent = from;
    const o = await getOrg(g.kind, g.id).catch(() => null);
    g.name = o ? o.name : `${g.kind} ${g.id}`; g.ticker = o ? o.ticker : '';
    document.getElementById('groupName').value = g.name;
    crumb();
    setStatus(st, `Reading ${g.name}'s kills from zKillboard…`);
    document.getElementById('groupDossier').hidden = true;
    affRender('load');
    const info = await esiJson(`${ESI}/${g.kind === 'alliance' ? 'alliances' : 'corporations'}/${g.id}/?datasource=tranquility`).catch(() => ({}));
    let corps = [];
    if(g.kind === 'alliance') corps = await esiJson(`${ESI}/alliances/${g.id}/corporations/?datasource=tranquility`).catch(() => []);
    const zk = await zkbCachedJson(`${ZKB}/stats/${path(g)}/`, false, 'group stats lookup', 'object', {who: 'Group Analyzer'}).then(r => r.data).catch(() => null);
    if(gen !== G.gen) return;
    G.info = {info, corps, zk}; affRender();
    const ls = await zkbCachedJson(`${ZKB}/losses/${path(g)}/`, false, 'group losses lookup', 'array', {who: 'Group Analyzer'}).then(r => r.data).catch(() => []);
    G.losses = ls;
    // kills: page by page until PD_FIGHTS complete fights (one more started), a year back or PD_PAGES (the Pilot Dossier's rule)
    for(let n = 1; n <= PD_PAGES; n++){
      const page = await readPage(g, n);
      if(gen !== G.gen) return;
      G.kills.push(...page); G.pages = n;
      const oldest = page.length ? Date.parse(page[page.length - 1].killmail_time) : 0;
      if(page.length < PD_PAGE_N){ G.stop = 'all'; break; }
      if(Date.now() - oldest > PD_YEAR_MS){ G.stop = 'year'; break; }
      if(fights(G.kills, []).length > PD_FIGHTS){ G.stop = 'fights'; break; }
      G.stop = 'pages';
    }
    await build();
    if(gen !== G.gen) return;
    setStatus(st, '');
    render();
    mkCount();
  }
  async function readOlder(){
    if(G.busy || !G.g) return;
    G.busy = true; render();
    const page = await readPage(G.g, G.pages + 1).catch(() => []);
    G.busy = false; G.pages++; G.kills.push(...page); G.stop = page.length < PD_PAGE_N ? 'all' : 'pages';
    await build(); G.shownF = Infinity; render(); mkCount();
  }
  // fights: the Pilot Dossier's rule (pdFights) on the group's own pilots: two items are one fight when they're within 3 hours and
  // share 2 of the group's pilots (1 when either had only 1 or 2 of them); a loss's group pilot is its victim. Victims never link kills.
  function fights(kills, losses){
    const g = G.g, items = [];
    for(const km of kills){ const gp = [...new Set(km.attackers.filter(a => isMember(g, a)).map(a => a.character_id))]; if(gp.length) items.push({km, gp, t: Date.parse(km.killmail_time), loss: false}); }
    for(const km of losses){ if(km.victim && km.victim.character_id) items.push({km, gp: [km.victim.character_id], t: Date.parse(km.killmail_time), loss: true}); }
    const n = items.length, parent = items.map((_, i) => i), find = (i) => { while(parent[i] !== i) i = parent[i] = parent[parent[i]]; return i; };
    const on = new Map(); items.forEach((it, i) => { for(const c of it.gp){ const l = on.get(c); if(l) l.push(i); else on.set(c, [i]); } });
    const shared = new Map();
    for(const ks of on.values()){
      if(ks.length < 2) continue;
      ks.sort((a, b) => items[a].t - items[b].t);
      for(let x = 0; x < ks.length; x++) for(let y = x + 1; y < ks.length; y++){
        const i = ks[x], j = ks[y]; if(items[j].t - items[i].t > PD_FIGHT_GAP_MS) break;
        if(find(i) === find(j)) continue;
        const key = Math.min(i, j) * n + Math.max(i, j), c = (shared.get(key) || 0) + 1; shared.set(key, c);
        if(c >= (Math.min(items[i].gp.length, items[j].gp.length) <= 2 ? 1 : 2)) parent[find(i)] = find(j);
      }
    }
    // two losses join when the same enemies killed both (2 shared attackers, 1 when either had only 1 or 2) within 3 hours
    const L = items.map((it, i) => [it, i]).filter(([it]) => it.loss).map(([it, i]) => ({i, t: it.t, a: new Set(it.km.attackers.map(a => a.character_id).filter(Boolean))}));
    for(let x = 0; x < L.length; x++) for(let y = x + 1; y < L.length; y++){
      if(Math.abs(L[x].t - L[y].t) > PD_FIGHT_GAP_MS || find(L[x].i) === find(L[y].i)) continue;
      let c = 0; for(const a of L[x].a) if(L[y].a.has(a)) c++;
      if(c >= (Math.min(L[x].a.size, L[y].a.size) <= 2 ? 1 : 2)) parent[find(L[x].i)] = find(L[y].i);
    }
    const by = new Map(); items.forEach((it, i) => { const r = find(i); if(!by.has(r)) by.set(r, []); by.get(r).push(it); });
    return [...by.values()];
  }
  // capsules: a victim whose ship is in the Capsule group (29, as EXCLUDED_HULL_GROUP_IDS says); left out of every count unless
  // "Count capsules" is on (G.pods). Fights still form from every kill read, so a pod kill can't split or join a fight.
  async function podIds(){
    const ids = new Set([...G.kills, ...G.losses].map(k => k.victim && k.victim.ship_type_id).filter(Boolean));
    await analyzeChunks([...ids].filter(id => !G.podIds.has(id)), async (id) => { try{ const t = await getType(id); if(t.group_id === 29) G.podIds.add(id); }catch(e){} }, 6);
  }
  async function build(){
    const g = G.g;
    await podIds();
    const isPod = (k) => !!k.victim && G.podIds.has(k.victim.ship_type_id);
    const kOld = G.kills.length ? Date.parse(G.kills[G.kills.length - 1].killmail_time) : 0;
    const losses = G.losses.filter(k => (G.stop === 'all' || Date.parse(k.killmail_time) >= kOld - PD_FIGHT_GAP_MS) && (G.pods || !isPod(k)));   // losses inside the span the kills cover
    const kills = G.pods ? G.kills : G.kills.filter(k => !isPod(k));
    const raw = fights(kills, losses);
    const ids = new Set(), hulls = new Map(), pilots = new Map(), corps = new Map(), systems = new Map(), times = [];
    const hullOf = (id) => { if(!hulls.has(id)) hulls.set(id, {id, kills: [], losses: [], pilots: new Map()}); return hulls.get(id); };
    const sizes = {solo: 0, small: 0, fleet: 0};
    const F = raw.map((items) => {
      const f = {kills: [], losses: [], pilots: new Map(), sys: new Map(), with: new Map(), vs: new Map(), iskK: 0, iskL: 0, maxN: 0};
      for(const it of items){
        const km = it.km, t = it.t;
        f.sys.set(km.solar_system_id, (f.sys.get(km.solar_system_id) || 0) + 1);
        systems.set(km.solar_system_id, (systems.get(km.solar_system_id) || 0) + 1);
        if(it.loss){
          const v = km.victim; f.losses.push({id: km.killmail_id, t, pilot: v.character_id, hull: v.ship_type_id, sys: km.solar_system_id, value: km.zkb && km.zkb.totalValue});
          f.iskL += (km.zkb && km.zkb.totalValue) || 0; ids.add(v.ship_type_id);
          hullOf(v.ship_type_id).losses.push({id: km.killmail_id, t, pilot: v.character_id, sys: km.solar_system_id, value: km.zkb && km.zkb.totalValue});
          if(!f.pilots.has(v.character_id)) f.pilots.set(v.character_id, {hull: v.ship_type_id, corp: v.corporation_id});
          for(const a of km.attackers) if(a.character_id){ const k = a.alliance_id ? `alliance:${a.alliance_id}` : `corporation:${a.corporation_id}`; f.vs.set(k, (f.vs.get(k) || 0) + 1); }
          continue;
        }
        const players = km.attackers.filter(a => a.character_id), n = players.length, size = pdSize(n);
        f.maxN = Math.max(f.maxN, n); sizes[size]++; times.push(t);
        f.kills.push({id: km.killmail_id, hash: km.zkb && km.zkb.hash, km, t, n, size, victim: km.victim});
        f.iskK += (km.zkb && km.zkb.totalValue) || 0;
        const mem = players.filter(a => isMember(g, a) && a.ship_type_id);
        for(const a of mem){
          if(!f.pilots.has(a.character_id) || f.pilots.get(a.character_id).loss) f.pilots.set(a.character_id, {hull: a.ship_type_id, corp: a.corporation_id});
          const r = pilots.get(a.character_id) || {n: 0, last: 0, corp: a.corporation_id}; r.n++; r.last = Math.max(r.last, t); pilots.set(a.character_id, r);
          ids.add(a.ship_type_id);
        }
        for(const a of players) if(!isMember(g, a)){ const k = a.alliance_id ? `alliance:${a.alliance_id}` : `corporation:${a.corporation_id}`; f.with.set(k, (f.with.get(k) || 0) + 1); }
        const v = km.victim, vk = v.alliance_id ? `alliance:${v.alliance_id}` : v.corporation_id ? `corporation:${v.corporation_id}` : null; if(vk) f.vs.set(vk, (f.vs.get(vk) || 0) + 1);
        ids.add(v.ship_type_id);
        const byHull = new Map(); for(const a of mem){ if(!byHull.has(a.ship_type_id)) byHull.set(a.ship_type_id, []); byHull.get(a.ship_type_id).push(a.character_id); }
        for(const [hid, ps] of byHull){ const h = hullOf(hid); h.kills.push({id: km.killmail_id, t, size, n, victim: v.ship_type_id, mates: [...byHull.keys()].filter(x => x !== hid)}); for(const p of ps){ const r = h.pilots.get(p) || {n: 0, last: 0}; r.n++; r.last = Math.max(r.last, t); h.pilots.set(p, r); } }
        for(const c of new Set(mem.map(a => a.corporation_id))) corps.set(c, (corps.get(c) || 0) + 1);
      }
      const ts = items.map(i => i.t); f.t0 = Math.min(...ts); f.t1 = Math.max(...ts);
      f.size = f.kills.length ? pdSize(f.maxN) : pdSize(f.pilots.size);
      return f;
    }).sort((a, b) => b.t1 - a.t1);
    const info = new Map();
    await analyzeChunks([...ids], async (id) => { try{ const t = await getType(id), gr = await getGroup(t.group_id); info.set(id, {name: t.name, cls: gr.name, group: t.group_id}); }catch(e){} }, 6);
    for(const id of [...hulls.keys()]){ const i = info.get(id); if(!i || EXCLUDED_HULL_GROUP_IDS.has(i.group)) hulls.delete(id); }
    for(const f of F){
      const mix = new Map(); for(const [, p] of f.pilots){ const i = info.get(p.hull); if(i && !EXCLUDED_HULL_GROUP_IDS.has(i.group)) mix.set(p.hull, (mix.get(p.hull) || 0) + 1); }
      f.mix = [...mix].sort((a, b) => b[1] - a[1]);
      const main = f.mix.find(([h]) => !NOT_MAIN.has((info.get(h) || {}).group)) || f.mix[0];
      f.main = main ? main[0] : null;
      f.type = f.main ? `${f.main}:${f.size}` : null;
    }
    // what they kill: the victims of the kills counted, by ship class (count, ISK, the hull killed most) and by group
    const vcls = new Map(), vgrp = new Map();
    for(const f of F) for(const k of f.kills){
      const i = info.get(k.victim.ship_type_id); k.vcls = i ? i.cls : 'Unknown';
      const r = vcls.get(k.vcls) || {cls: k.vcls, n: 0, isk: 0, hulls: new Map()}; r.n++; r.isk += (k.km.zkb && k.km.zkb.totalValue) || 0; r.hulls.set(k.victim.ship_type_id, (r.hulls.get(k.victim.ship_type_id) || 0) + 1); vcls.set(k.vcls, r);
      const v = k.victim, gk = v.alliance_id ? `alliance:${v.alliance_id}` : v.corporation_id ? `corporation:${v.corporation_id}` : null; if(gk) vgrp.set(gk, (vgrp.get(gk) || 0) + 1);
    }
    for(const r of vcls.values()) r.top = [...r.hulls].sort((a, b) => b[1] - a[1]);
    // the oldest fight may be cut off where the read stopped
    if(G.stop !== 'all' && F.length){ const o = F[F.length - 1]; o.cut = o.t0 - kOld < PD_FIGHT_GAP_MS; }
    const types = new Map();
    for(const f of F){ if(!f.type) continue; const r = types.get(f.type) || {key: f.type, hull: f.main, size: f.size, n: 0, pilots: [], extra: new Map()}; r.n++; r.pilots.push(f.pilots.size);
      for(const [h, c] of f.mix) if(h !== f.main) r.extra.set(h, (r.extra.get(h) || 0) + c); types.set(f.type, r); }
    const names = new Map();
    const want = new Set([...pilots.keys(), ...corps.keys(), ...systems.keys()]); for(const f of F){ for(const p of f.pilots.keys()) want.add(p); for(const k of f.kills) if(k.victim.character_id) want.add(k.victim.character_id); }
    try{ const L = [...want]; for(let i = 0; i < L.length; i += 1000) for(const x of await resolveIdsToNames(L.slice(i, i + 1000))) names.set(x.id, x.name); }catch(e){}
    const allT = F.flatMap(f => [f.t0, f.t1]);
    const nPods = G.kills.filter(isPod).length + G.losses.filter(k => isPod(k) && (G.stop === 'all' || Date.parse(k.killmail_time) >= kOld - PD_FIGHT_GAP_MS)).length;
    G.d = {nPods, vcls: [...vcls.values()].sort((a, b) => b.n - a.n), vgrp: [...vgrp].sort((a, b) => b[1] - a[1]), F, types: [...types.values()].sort((a, b) => b.n - a.n), hulls: [...hulls.values()].map(h => Object.assign(h, info.get(h.id))), info, sizes, times, systems, pilots, corps, names,
      nKills: F.reduce((s, f) => s + f.kills.length, 0), nLosses: F.reduce((s, f) => s + f.losses.length, 0), from: Math.min(...allT), to: Math.max(...allT)};
  }

  // ---- drawing ----
  const nm = (id) => (G.d.info.get(id) || {}).name || `type ${id}`;
  const who = (id) => G.d.names.get(id) || `pilot ${id}`;
  const day = (t) => new Date(t).toLocaleDateString('en-US', {month: 'short', day: 'numeric'});
  const hm = (t) => new Date(t).toLocaleTimeString('en-GB', {hour: '2-digit', minute: '2-digit'});
  const dur = (ms) => { const m = Math.round(ms / 60000); return m < 1 ? 'one kill' : m < 60 ? `${m} min` : `${Math.floor(m / 60)} h ${String(m % 60).padStart(2, '0')}`; };
  const sizeWord = {solo: 'solo', small: 'gang', fleet: 'fleet'};
  // a hull's icon from CCP's image server, as the page's scan rail draws them (.sr-ico; data-imgfail hides a failed one)
  const ico = (id, big) => `<img class="gd-ico${big ? ' l' : ''}" src="https://images.evetech.net/types/${Number(id)}/icon?size=${big ? 64 : 32}" alt="" loading="lazy" data-imgfail="hide">`;
  const typeLabel = (t) => `${nm(t.hull)} ${sizeWord[t.size]}`;
  const tkList = (map, max) => [...map].sort((a, b) => b[1] - a[1]).slice(0, max).map(([k, n]) => { const [kind, id] = k.split(':'); return `${orgTickerHtml(kind, id)}<span class="c"> ${n}</span>`; }).join('');
  function fightHtml(f, i){
    const open = G.open === i, sys = [...f.sys].sort((a, b) => b[1] - a[1]), s0 = sys[0][0];
    const mixTxt = f.mix.slice(0, 3).map(([h, c]) => `<span class="h" title="${escapeHtml(nm(h))}">${ico(h)}${escapeHtml(nm(h))} ${c}</span>`).join('') + (f.mix.length > 3 ? `<span class="h pd-dim">+${f.mix.slice(3).reduce((s, x) => s + x[1], 0)} in ${f.mix.length - 3} more</span>` : '');
    const bar = `<span class="gd-mix" aria-hidden="true">${f.mix.map(([h, c], j) => `<i style="flex:${c};background:${PD_COLOR[f.size]};opacity:${[1, .6, .38, .22][Math.min(j, 3)]}" title="${escapeHtml(nm(h))} ${c}"></i>`).join('')}</span>`;
    const withL = f.with.size ? `<span>with ${tkList(f.with, 2)}</span>` : '<span>alone</span>', vsL = f.vs.size ? `<span>against ${tkList(f.vs, 2)}</span>` : '';
    const res = `<b>${f.kills.length}</b> kill${f.kills.length === 1 ? '' : 's'} · <b class="${f.losses.length ? 'bad' : ''}">${f.losses.length}</b> lost<small>+${paIsk(f.iskK) || '0'} / −${paIsk(f.iskL) || '0'}</small>`;
    const tag = `<span class="gd-tag" style="background:${PD_COLOR[f.size]}">${sizeWord[f.size]}</span>`;
    const exp = `<button type="button" class="pd-exp" data-gd-f="${i}" aria-expanded="${open}" aria-label="${open ? 'Hide' : 'Show'} this fight's pilots and fits" title="${open ? 'Hide' : 'Show'} its pilots and fits">${IT_CHEV}</button>`;
    return `<div class="pd-rw${open ? ' open' : ''}"><div class="pd-rh">${exp}<button type="button" class="gd-frow" data-gd-f="${i}" aria-expanded="${open}">
      <span class="gd-when"><b>${day(f.t1)} ${hm(f.t0)}</b><small>${dur(f.t1 - f.t0)}${f.cut ? ' <span class="gd-cut">· may be cut off</span>' : ''}</small></span>
      <span class="gd-where">${sysNameHtml(s0, G.d.names.get(s0) || '')}${pdRegionHtml(s0)}${sys.length > 1 ? `<small>+${sys.length - 1} system${sys.length === 2 ? '' : 's'}</small>` : ''}</span>
      <span class="gd-side">${bar}<span class="txt"><b>${f.pilots.size}</b> pilot${f.pilots.size === 1 ? '' : 's'}${tag}${mixTxt}</span></span>
      <span class="gd-vs">${withL}${vsL}</span>
      <span class="gd-res">${res}</span></button></div>${open ? fightX(f, i) : ''}</div>`;
  }
  function fightX(f, i){
    const by = new Map(); for(const [p, r] of f.pilots){ if(!by.has(r.hull)) by.set(r.hull, []); by.get(r.hull).push(p); }
    const lostBy = new Map(); for(const l of f.losses) lostBy.set(l.hull, (lostBy.get(l.hull) || 0) + 1);
    const groups = [...by].sort((a, b) => b[1].length - a[1].length);
    const ph = groups.map(([h, ps]) => {
      const key = `${i}:${h}`, open = G.hg.has(key) || groups.length === 1, lost = lostBy.get(h);
      const names = ps.sort((a, b) => who(a).localeCompare(who(b))).map(p => `<button type="button" class="gd-pl" data-gd-pilot="${p}" data-gd-hull="${h}" title="${escapeHtml(who(p))}: open in the Pilot Analyzer on the ${escapeHtml(nm(h))}">${escapeHtml(who(p))}</button>`).join('');
      return `<div class="gd-hg"><button type="button" class="gd-hgb" data-gd-hg="${key}" aria-expanded="${open}" title="${open ? 'Hide' : 'Show'} who flew the ${escapeHtml(nm(h))}">${IT_CHEV}${ico(h, true)}<b>${escapeHtml(nm(h))}</b><span class="cls">${escapeHtml((G.d.info.get(h) || {}).cls || '')}</span>${lost ? `<span class="lost">${lost} lost</span>` : ''}<span class="c">${ps.length}</span></button>${open ? `<div class="gd-hgl">${names}</div>` : ''}</div>`;
    }).join('');
    const allOpen = groups.length > 1 && groups.every(([h]) => G.hg.has(`${i}:${h}`));
    const hall = groups.length > 1 ? `<button type="button" class="gd-hall" data-gd-hall="${i}">${allOpen ? 'Close all' : 'Open all'}</button>` : '';
    const ll = f.losses.sort((a, b) => b.t - a.t).map(l => `<div class="gd-r gd-l"><span class="t">${hm(l.t)}</span><span class="gd-lw">${ico(l.hull)} <button type="button" class="gd-pl" data-gd-pilot="${l.pilot}" data-gd-hull="${l.hull}" title="${escapeHtml(who(l.pilot))}: open in the Pilot Analyzer">${escapeHtml(who(l.pilot))}</button> <span class="pd-dim">${escapeHtml(nm(l.hull))}</span></span><span class="n">${l.value ? paIsk(l.value) : '—'}</span><button type="button" class="gd-fit" data-gd-fit="${l.id}" data-gd-hull="${l.hull}" title="Open this ${escapeHtml(nm(l.hull))} fit (${escapeHtml(who(l.pilot))}, ${day(l.t)}) in the Fit Analyzer">Fit ›</button></div>`).join('');
    const go = f.kills.length ? `<button type="button" data-gd-fleet="${i}">Open in the Fleet tab ›</button><p>Its ${pdPl(f.kills.length, 'kill')} to pick from, every pilot on them, and their fits on request (zKillboard lookups, as from Intel).</p>` : '<p>No kills in this fight: nothing to open in the Fleet tab.</p>';
    return `<div class="pd-kills" role="region" aria-label="Fight ${day(f.t1)}: pilots and fits"><div class="gd-x f3">
      <div><div class="k">Their pilots, by hull · ${f.pilots.size}${hall}</div>${ph}</div>
      <div><div class="k">Their losses here · ${f.losses.length} fit${f.losses.length === 1 ? '' : 's'}</div>${ll || '<div class="pd-msg pd-dim">No losses in this fight: no fit of theirs to show. The Fleet tab can look fits up.</div>'}</div>
      <div class="gd-go"><div class="k">The whole fight</div>${go}</div></div></div>`;
  }
  // round 1's hull rows (the Hulls view)
  const last = (h, mode) => mode === 'all' ? Math.max(...h.kills.map(k => k.t), ...h.losses.map(l => l.t)) : Math.max(...h.kills.filter(k => k.size === mode).map(k => k.t));
  function hullRows(mode){
    const out = [];
    for(const h of G.d.hulls){ const ks = mode === 'all' ? h.kills : h.kills.filter(k => k.size === mode); if(mode !== 'all' && !ks.length) continue; out.push({h, ks, last: last(h, mode)}); }
    return out.sort((a, b) => b.last - a.last || b.ks.length - a.ks.length);
  }
  function hullHtml({h, ks, last: lt}){
    const sz = {solo: 0, small: 0, fleet: 0}; for(const k of h.kills) sz[k.size]++;
    const med = pdMedian(ks.map(k => k.n)), open = G.open === `h${h.id}`;
    const mates = pdTop(ks.flatMap(k => k.mates), 3, nm).map(([id, n]) => `${nm(id)} ${n}`).join(' · ');
    const vic = pdTop(ks.map(k => (G.d.info.get(k.victim) || {}).cls).filter(Boolean), 2, x => x).map(([c, n]) => `${c} ${n}`).join(' · ');
    const bar = h.kills.length ? `<span class="bar" aria-hidden="true">${PD_SIZES.map(([v]) => `<i style="flex:${sz[v]};background:${PD_COLOR[v]}"></i>`).join('')}</span>` : '';
    const sub = `${h.pilots.size} pilot${h.pilots.size === 1 ? '' : 's'} · ${h.losses.length ? `${h.losses.length} loss${h.losses.length === 1 ? '' : 'es'} (fits)` : 'no losses read'}`;
    const exp = `<button type="button" class="pd-exp" data-gd-exp="${h.id}" aria-expanded="${open}" aria-label="${open ? 'Hide' : 'Show'} who flew the ${escapeHtml(h.name)} and the group’s fits">${IT_CHEV}</button>`;
    return `<div class="pd-rw${open ? ' open' : ''}"><div class="pd-rh">${exp}<button type="button" class="pd-row${open ? ' sel' : ''}" data-gd-exp="${h.id}" aria-pressed="${open}">
      <span class="pd-hull"><span class="nm">${ico(h.id, true)}${escapeHtml(h.name)}<span class="cls">${escapeHtml(h.cls || '')}</span></span><span class="pd-sub">${escapeHtml(sub)}</span></span>
      <span class="pd-n k">${ks.length}</span><span class="pd-gang">${bar}<span>${med === null ? '<span class="pd-dim">no kills</span>' : `usually <b>${med}</b>`}</span></span>
      <span class="pd-w">${h.pilots.size ? `<b>${h.pilots.size}</b> pilot${h.pilots.size === 1 ? '' : 's'}` : '<span class="pd-dim">—</span>'}</span><span class="pd-f">${escapeHtml(mates) || '<span class="pd-dim">—</span>'}</span>
      <span class="pd-v pd-dim">${escapeHtml(vic) || '—'}</span><span class="pd-n pd-last">${Number.isFinite(lt) ? pdAgo(lt) : '—'}</span></button></div>${open ? hullX(h) : ''}</div>`;
  }
  function hullX(h){
    const ps = [...h.pilots].sort((a, b) => b[1].last - a[1].last), np = G.shownP[h.id] || 8;
    const ls = [...h.losses].sort((a, b) => b.t - a.t), nl = G.shownL[h.id] || 6;
    const pl = ps.slice(0, np).map(([id, r]) => { const c = G.d.pilots.get(id); return `<div class="gd-r gd-p"><button type="button" class="gd-pl" data-gd-pilot="${id}" data-gd-hull="${h.id}" title="${escapeHtml(who(id))}: open in the Pilot Analyzer on the ${escapeHtml(h.name)}">${escapeHtml(who(id))}</button>${orgTickerHtml('corporation', c && c.corp)}<span class="n">${r.n} kill${r.n === 1 ? '' : 's'} · ${pdAgo(r.last)}</span></div>`; }).join('');
    const ll = ls.slice(0, nl).map(l => `<div class="gd-r gd-l"><span class="t">${day(l.t)}</span><span class="gd-lw"><button type="button" class="gd-pl" data-gd-pilot="${l.pilot}" data-gd-hull="${h.id}">${escapeHtml(who(l.pilot))}</button> <span class="pd-dim">${sysNameHtml(l.sys, G.d.names.get(l.sys) || '')}</span></span><span class="n">${l.value ? paIsk(l.value) : '—'}</span><button type="button" class="gd-fit" data-gd-fit="${l.id}" data-gd-hull="${h.id}" title="Open this fit in the Fit Analyzer">Fit ›</button></div>`).join('');
    const more = (n, shown, key, w) => n > shown ? `<div class="pdk-more"><button type="button" data-gd-more="${key}:${h.id}">Show ${Math.min(10, n - shown)} more</button><button type="button" data-gd-more="${key}all:${h.id}">Show all ${n}</button><span>${shown} of ${n} ${w}</span></div>` : '';
    return `<div class="pd-kills"><div class="gd-x">
      <div><div class="k">Who flew it · ${ps.length}</div>${pl || '<div class="pd-msg pd-dim">None among the kills read.</div>'}${more(ps.length, np, 'p', 'pilots')}</div>
      <div><div class="k">The group’s losses in it · ${ls.length} fits</div>${ll || '<div class="pd-msg pd-dim">No losses in it among those read.</div>'}${more(ls.length, nl, 'l', 'losses')}</div></div></div>`;
  }
  function render(){
    const box = document.getElementById('groupDossier'), d = G.d;
    if(!d){ box.hidden = true; return; }
    box.hidden = false;
    const span = `${day(d.from)} – ${day(d.to)}`;
    const why = {pages: `${PD_PAGES} pages`, year: 'a year back', all: 'all their kills', fights: `${PD_FIGHTS} fights`}[G.stop] || '';
    const ctx = ctxHtml(`${pdPl(d.F.length, 'fight')} · ${pdPl(d.nKills, 'kill')}, ${pdPl(d.nLosses, 'loss')} · ${span}${G.busy ? ' · reading older kills…' : ''}`, '',
      `Read from zKillboard until ${PD_FIGHTS} fights, a year back or ${PD_PAGES} pages of ${PD_PAGE_N} kills, whichever came first: stopped at ${why} (${G.pages} page${G.pages === 1 ? '' : 's'} read). Losses: those inside the same span.`);
    const older = G.stop !== 'all' && G.stop !== 'year' ? `<button type="button" data-gd-older="1"${G.busy ? ' disabled' : ''}>${G.busy ? '<span class="busy-spin" aria-hidden="true"></span>Reading…' : 'Read older'}</button>` : '';
    // corporations: the busiest SA_CORPS_SHOWN, then the System Analyzer's "Show N more corporations"
    let corps = '';
    if(G.g.kind === 'alliance' && d.corps.size){
      const C = [...d.corps].sort((a, b) => b[1] - a[1]), shown = G.allCorps ? C : C.slice(0, SA_CORPS_SHOWN), all = (G.info.corps || []).length;
      const more = C.length > SA_CORPS_SHOWN ? `<span class="sa-cmore"><button type="button" data-gd-corps="${G.allCorps ? 0 : 1}" aria-expanded="${G.allCorps}">${G.allCorps ? 'Show fewer corporations' : `Show ${C.length - SA_CORPS_SHOWN} more corporations`}</button></span>` : '';
      corps = `<div class="gd-line" data-gd="corps"><span class="k" title="Corporations with a pilot on these kills, busiest first; the number is the kills they were on (one kill can count for several corporations)">Corporations · ${C.length}${all ? ` of ${all}` : ''} on these kills</span>${shown.map(([id, n]) => `<span><button type="button" class="gd-lk" data-gd-corp="${id}" title="Open ${escapeHtml(G.d.names.get(id) || '')} in the Group Analyzer">${escapeHtml(G.d.names.get(id) || `corporation ${id}`)}</button> ${orgTickerHtml('corporation', id)}<span class="c">${n}</span></span>`).join('')}${more}</div>`;
    }
    const fleetsL = d.types.length ? `<div class="gd-fl" role="group" aria-label="Fleets they bring"><span class="k">Fleets they bring</span>${d.types.slice(0, 6).map(t => {
      const tip = `${typeLabel(t)}: ${pdPl(t.n, 'fight')}, usually ${pdMedian(t.pilots)} pilot${pdMedian(t.pilots) === 1 ? '' : 's'}${t.extra.size ? `, with ${[...t.extra].sort((a, b) => b[1] - a[1]).slice(0, 3).map(([h, c]) => `${nm(h)} ×${Math.max(1, Math.round(c / t.n))}`).join(', ')}` : ''}. Press to show only these fights.`;
      return `<button type="button" data-gd-type="${t.key}" aria-pressed="${G.fleet === t.key}" title="${escapeHtml(tip)}">${ico(t.hull)}<i style="background:${PD_COLOR[t.size]}"></i>${escapeHtml(typeLabel(t))}<span class="c">×${t.n} · ≈${pdMedian(t.pilots)}</span></button>`;
    }).join('')}</div>` : '';
    // what they kill: one line per victim class (the class itself a filter), its hulls beside it (each a filter); the busiest
    // VK_SHOWN classes, then "Show N more classes"; then the groups they kill most
    const VK_SHOWN = 6, vks = G.allVk ? d.vcls : d.vcls.slice(0, VK_SHOWN);
    const killsL = d.vcls.length ? `<div class="gd-vk" role="group" aria-label="What they kill"><div class="k">What they kill <span class="gd-vg">· mostly ${d.vgrp.slice(0, 4).map(([k, n]) => { const [kind, id] = k.split(':'); return `${orgTickerHtml(kind, id)} ${n}`; }).join(' · ')}</span></div>
      ${vks.map(r => `<div class="gd-vr"><button type="button" class="gd-vc" data-gd-vc="${escapeHtml(r.cls)}" aria-pressed="${G.vclass === r.cls}" title="${escapeHtml(`${r.cls}: ${pdPl(r.n, 'kill')}, ${paIsk(r.isk) || '0'} ISK. Press to show only fights with these kills.`)}"><b>${escapeHtml(r.cls)}</b><span class="c">${r.n} · ${paIsk(r.isk) || '0'}</span></button><span class="gd-vh">${r.top.map(([h, c]) => `<button type="button" data-gd-vh="${h}" aria-pressed="${G.vhull === h}" title="${escapeHtml(`${nm(h)}: ${pdPl(c, 'kill')}. Press to show only fights with these kills.`)}">${ico(h)}${escapeHtml(nm(h))}<span class="c">×${c}</span></button>`).join('')}</span></div>`).join('')}
      ${d.vcls.length > VK_SHOWN ? `<div class="sa-cmore"><button type="button" data-gd-allvk="${G.allVk ? 0 : 1}" aria-expanded="${!!G.allVk}">${G.allVk ? 'Show fewer classes' : `Show ${d.vcls.length - VK_SHOWN} more classes`}</button></div>` : ''}</div>` : '';
    const view = `<span class="pd-seg" role="group" aria-label="Show"><button type="button" data-gd-view="fights" aria-pressed="${G.view === 'fights'}"${G.view === 'fights' ? ' class="on"' : ''}>Fights<b>${d.F.length}</b></button><button type="button" data-gd-view="hulls" aria-pressed="${G.view === 'hulls'}"${G.view === 'hulls' ? ' class="on"' : ''}>Hulls<b>${d.hulls.length}</b></button></span>`;
    const cnt = {all: d.F.length, solo: 0, small: 0, fleet: 0}; for(const f of d.F) cnt[f.size]++;
    const seg = `<span class="pd-seg" role="group" aria-label="Size">${[['all', 'All'], ...PD_SIZES].map(([v, l]) => `<button type="button" data-gd-mode="${v}" aria-pressed="${G.mode === v}"${G.mode === v ? ' class="on"' : ''}>${l.replace(' gang', '<span class="pd-long"> gang</span>')}<b>${G.view === 'fights' ? cnt[v] : v === 'all' ? d.sizes.solo + d.sizes.small + d.sizes.fleet : d.sizes[v]}</b></button>`).join('')}</span>`;
    let body;
    if(G.view === 'fights'){
      const list = d.F.map((f, i) => [f, i]).filter(([f]) => (G.mode === 'all' || f.size === G.mode) && (!G.fleet || f.type === G.fleet) && (!G.vclass || f.kills.some(k => k.vcls === G.vclass)) && (!G.vhull || f.kills.some(k => k.victim.ship_type_id === G.vhull)));
      const shown = list.slice(0, G.shownF);
      body = `<div class="gd-fcols" aria-hidden="true"><span>When</span><span>Where</span><span>Their side</span><span>With · against</span><span class="r">Result</span></div>
        ${shown.map(([f, i]) => fightHtml(f, i)).join('') || '<div class="pr-msg pd-msg">No fights of that kind among those read.</div>'}
        ${list.length > shown.length ? `<div class="pdk-more pd-more"><button type="button" data-gd-morefights="1">${IT_CHEV}Show ${Math.min(10, list.length - shown.length)} more fights</button><span>${shown.length} of ${list.length}</span></div>` : ''}`;
    } else {
      const all = hullRows(G.mode), shown = G.allHulls ? all : all.slice(0, PD_ROWS);
      body = `<div class="pd-cols" aria-hidden="true"><span>Hull</span><span class="r">Kills</span><span>Gang size</span><span>Pilots</span><span>Flies with</span><span>Kills mostly</span><span class="r">Last</span></div>
        ${shown.map(hullHtml).join('')}${all.length > PD_ROWS ? `<div class="pdk-more pd-more"><button type="button" data-gd-allhulls="${G.allHulls ? 0 : 1}">${IT_CHEV}${G.allHulls ? 'Show fewer' : `Show ${all.length - PD_ROWS} more hulls`}</button></div>` : ''}`;
    }
    const hrs = new Array(24).fill(0); for(const t of d.times) hrs[new Date(t).getHours()]++;
    const hmax = Math.max(1, ...hrs);
    const hours = hrs.map((n, i) => `<i style="height:${n ? Math.max(3, Math.round(n / hmax * 30)) : 1}px" title="${String(i).padStart(2, '0')}:00, your time: ${n} kill${n === 1 ? '' : 's'}"></i>`).join('');
    const sys = [...d.systems].sort((a, b) => b[1] - a[1]);
    const sysTop = sys.slice(0, 3).map(([id, n]) => `<b>${sysNameHtml(id, d.names.get(id) || `system ${id}`)}</b>${pdRegionHtml(id)} ${n}`).join(' · ');
    const top = [...d.pilots].sort((a, b) => b[1].n - a[1].n).slice(0, 5);
    const foot = `<div class="pd-foot">
        <div><div class="k">Active, your time (${pdTz()})</div><div class="pd-hours">${hours}</div><div class="pd-axis"><span>00</span><span>06</span><span>12</span><span>18</span><span>23</span></div></div>
        <div><div class="k">Usual systems</div><div class="v">${sysTop}${sys.length > 3 ? ` · ${sys.length - 3} others` : ''}</div></div>
        <div><div class="k">Most kills</div><div class="v">${top.map(([id, r]) => `<button type="button" class="gd-lk" style="all:unset;cursor:pointer;font-weight:600;color:var(--heading)" data-gd-pilot="${id}">${escapeHtml(who(id))}</button> ${r.n}`).join(' · ')}</div></div>
      </div>`;
    const head = `<div class="pd-head"><h3>${escapeHtml(cardName('gdossier'))}</h3>${ctx}<span class="sa-sp"></span>${older}${infoBtnHtml('gdossier')}</div>`;
    const pods = `<label class="mys-use" title="${escapeHtml(`Capsule kills and losses: ${d.nPods} among those read. Off: left out of every count, result and ISK total. On: counted, as zKillboard counts them.`)}"><input type="checkbox" class="mys-sw" role="switch" data-gd-pods${G.pods ? ' checked' : ''}> Count capsules <span class="pd-dim">${d.nPods}</span></label>`;
    const L = G.layout;
    { const sn = document.getElementById('gdSnap'); sn.hidden = true; sn.innerHTML = ''; }
    if(L === '6'){
      box.innerHTML = `${head}${fleetsL}${killsL}${corps}
        <div class="gd-bar2">${view}${seg}${pods}${G.fleet || G.vclass || G.vhull ? `<span class="pd-dim" style="font:400 12.5px var(--sans)">Only ${[G.fleet ? escapeHtml(typeLabel(d.types.find(t => t.key === G.fleet) || {hull: 0, size: 'fleet'})) : '', G.vclass ? `fights with ${escapeHtml(G.vclass)} kills` : '', G.vhull ? `fights with ${escapeHtml(nm(G.vhull))} kills` : ''].filter(Boolean).join(', ')} · <button type="button" class="gd-lk" data-gd-clear="1" style="all:unset;cursor:pointer;color:var(--cyan)">show all</button></span>` : ''}</div>
        ${body}${foot}`;
    } else {
      const parts = layoutParts(d, {view, seg, pods});
      const snap = document.getElementById('gdSnap'), up = L === 'F' || L === 'I';
      snap.hidden = !up && L !== 'H'; snap.innerHTML = L === 'F' ? foot : L === 'H' ? idStrip('') : L === 'I' ? idStrip(foot) : '';
      box.innerHTML = 'BEFGHI'.includes(L)
        ? `${head}<div class="gdl-b${G.railOpen ? ' rail-open' : ''}"><aside class="gdl-rail" aria-label="Filters">${parts.rail}</aside><div class="gdl-main">${parts.top}${body}</div></div>${up ? '' : foot}`
        : `${head}${parts.top}${body}${foot}`;
    }
    affRender(); fillOrgTickers(document.getElementById('groupAff'));
    document.getElementById('groupAff').hidden = 'HI'.includes(G.layout) && G.layout !== '6';
    document.querySelector('#tabGroup .pa-top').classList.toggle('gd-noaff', 'HI'.includes(G.layout) && G.layout !== '6');
    fillOrgTickers(box);
  }

  // ---- round 7: layouts for the summaries and filters ----
  // What the area holds, by job: summaries that filter (fleets they bring, what they kill, size), view settings (Fights | Hulls,
  // Count capsules), navigation (corporations, pilots: they open something else, so they go to the side panel / foot), and the
  // filters in force. Every layout shows the filters in force in one place (gdActive), with a × each and Clear all.
  function gdActive(d){
    const chips = [];
    if(G.mode !== 'all') chips.push(['mode', PD_SIZES.find(([v]) => v === G.mode)[1]]);
    if(G.fleet){ const t = d.types.find(x => x.key === G.fleet); chips.push(['fleet', t ? typeLabel(t) : 'fleet']); }
    if(G.vclass) chips.push(['vclass', `${G.vclass} kills`]);
    if(G.vhull) chips.push(['vhull', `${nm(G.vhull)} kills`]);
    if(!chips.length) return '';
    return `<div class="gd-act" aria-label="Filters in force"><span class="k">Showing</span>${chips.map(([k, l]) => `<button type="button" class="gd-chip" data-gd-x="${k}" title="Remove this filter">${escapeHtml(l)}<span aria-hidden="true">×</span></button>`).join('')}<button type="button" class="gd-clr" data-gd-clear="1">Clear all</button></div>`;
  }
  const fleetTip = (t) => `${typeLabel(t)}: ${pdPl(t.n, 'fight')}, usually ${pdMedian(t.pilots)} pilot${pdMedian(t.pilots) === 1 ? '' : 's'}${t.extra.size ? `, with ${[...t.extra].sort((a, b) => b[1] - a[1]).slice(0, 3).map(([h, c]) => `${nm(h)} ×${Math.max(1, Math.round(c / t.n))}`).join(', ')}` : ''}.`;
  const mostly = (d) => d.vgrp.slice(0, 3).map(([k, n]) => { const [kind, id] = k.split(':'); return `${orgTickerHtml(kind, id)} ${n}`; }).join(' · ');
  const share = (n, max) => `<span class="gd-sh" aria-hidden="true"><i style="width:${Math.max(4, Math.round(n / max * 100))}%"></i></span>`;
  // a fleet type as a row: icon, name, fights, usual size, a bar for its share
  function fleetRow(t, max){
    return `<button type="button" class="gd-row" data-gd-type="${t.key}" aria-pressed="${G.fleet === t.key}" title="${escapeHtml(fleetTip(t) + ' Press to show only these fights.')}">${ico(t.hull)}<span class="nm">${escapeHtml(nm(t.hull))} <span class="sz" style="color:${PD_COLOR[t.size]}">${sizeWord[t.size]}</span></span>${share(t.n, max)}<span class="c"><b>${t.n}</b> · ≈${pdMedian(t.pilots)}</span></button>`;
  }
  // a victim class as a row, folding open to its hulls
  function classRow(r, max, fold){
    const open = G.vkOpen.has(r.cls);
    const icons = r.top.slice(0, 4).map(([h]) => ico(h)).join('');
    const row = `<div class="gd-cr${open ? ' open' : ''}">${fold ? `<button type="button" class="gd-cx" data-gd-vkx="${escapeHtml(r.cls)}" aria-expanded="${open}" aria-label="${open ? 'Hide' : 'Show'} the ${escapeHtml(r.cls)} hulls">${IT_CHEV}</button>` : ''}<button type="button" class="gd-row" data-gd-vc="${escapeHtml(r.cls)}" aria-pressed="${G.vclass === r.cls}" title="${escapeHtml(`${r.cls}: ${pdPl(r.n, 'kill')}, ${paIsk(r.isk) || '0'} ISK. Most often ${r.top.slice(0, 3).map(([h, c]) => `${nm(h)} ${c}`).join(', ')}. Press to show only fights with these kills.`)}"><span class="nm">${escapeHtml(r.cls)}</span><span class="ics">${icons}</span>${share(r.n, max)}<span class="c"><b>${r.n}</b> · ${paIsk(r.isk) || '0'}</span></button></div>`;
    const hulls = open || !fold ? `<div class="gd-hl">${r.top.map(([h, c]) => `<button type="button" data-gd-vh="${h}" aria-pressed="${G.vhull === h}" title="${escapeHtml(`${nm(h)}: ${pdPl(c, 'kill')}. Press to show only fights with these kills.`)}">${ico(h)}${escapeHtml(nm(h))}<span class="c">×${c}</span></button>`).join('')}</div>` : '';
    return row + (fold ? (open ? hulls : '') : hulls);
  }
  // one sentence that reads the group, every phrase a filter (layouts C and E)
  function readLine(d){
    const t0 = d.types.slice(0, 2), c0 = d.vcls.slice(0, 2);
    return `<p class="gd-read">Mostly flies ${t0.map(t => `<button type="button" data-gd-type="${t.key}" aria-pressed="${G.fleet === t.key}" title="${escapeHtml(fleetTip(t))}">${ico(t.hull)}${escapeHtml(typeLabel(t))}s</button> <span class="pd-dim">(${t.n} fights, ≈${pdMedian(t.pilots)})</span>`).join(' and ')}. Mostly kills ${c0.map(r => `<button type="button" data-gd-vc="${escapeHtml(r.cls)}" aria-pressed="${G.vclass === r.cls}">${ico(r.top[0][0])}${escapeHtml(r.cls)}s</button> <span class="pd-dim">(${r.n})</span>`).join(' and ')}, mostly ${mostly(d)}.</p>`;
  }
  function layoutParts(d, {view, seg, pods}){
    const L = G.layout, tmax = Math.max(1, ...d.types.map(t => t.n)), cmax = Math.max(1, ...d.vcls.map(r => r.n));
    const types = G.allTypes ? d.types : d.types.slice(0, 6), classes = G.allVk ? d.vcls : d.vcls.slice(0, 6);
    const moreT = d.types.length > 6 ? `<button type="button" class="gd-more" data-gd-alltypes="${G.allTypes ? 0 : 1}">${G.allTypes ? 'Fewer' : `${d.types.length - 6} more`}</button>` : '';
    const moreC = d.vcls.length > 6 ? `<button type="button" class="gd-more" data-gd-allvk="${G.allVk ? 0 : 1}">${G.allVk ? 'Fewer' : `${d.vcls.length - 6} more classes`}</button>` : '';
    const tools = `<div class="gd-tools">${view}${seg}${pods}</div>`;
    if(L === 'A'){   // A: two panels side by side, "They bring" | "They kill"; hulls fold under each class
      return {top: `<div class="gdl-a"><section><h4>They bring <span class="pd-dim">fleets by main hull · fights · usual pilots</span></h4>${types.map(t => fleetRow(t, tmax)).join('')}${moreT}</section>
        <section><h4>They kill <span class="pd-dim">mostly ${mostly(d)}</span></h4>${classes.map(r => classRow(r, cmax, true)).join('')}${moreC}</section></div>${tools}${gdActive(d)}`};
    }
    if('BEFGHI'.includes(L)){   // B: (E: the same plus C's one-line read above the list) a filter column on the left (as Intel's map), the list on the right; on a phone it folds behind "Filters"
      const n = (G.mode !== 'all') + !!G.fleet + !!G.vclass + !!G.vhull;
      const sec = (k, title, inner) => { const shut = G.railShut.has(k); return `<section class="gdl-rs"><button type="button" class="gdl-rh" data-gd-rs="${k}" aria-expanded="${!shut}">${IT_CHEV}${title}</button>${shut ? '' : `<div class="gdl-rb">${inner}</div>`}</section>`; };
      const cnt = {all: d.F.length, solo: 0, small: 0, fleet: 0}; for(const f of d.F) cnt[f.size]++;
      const sizes = [['all', 'All'], ...PD_SIZES].map(([v, l]) => `<button type="button" class="gd-row" data-gd-mode="${v}" aria-pressed="${G.mode === v}"><span class="nm">${l}</span><span class="c"><b>${cnt[v]}</b></span></button>`).join('');
      return {rail: `<button type="button" class="gdl-rtog" data-gd-rail="1" aria-expanded="${!!G.railOpen}">Filters${n ? ` · ${n}` : ''}${IT_CHEV}</button><div class="gdl-rin">
          ${sec('view', 'Show', `<div class="gd-tools">${view}</div>${pods}`)}${sec('size', 'Size', sizes)}
          ${sec('fleet', 'They bring', types.map(t => fleetRow(t, tmax)).join('') + moreT)}${sec('kill', `They kill`, `<div class="gd-mostly pd-dim">mostly ${mostly(d)}</div>` + classes.map(r => classRow(r, cmax, true)).join('') + moreC)}${'GHI'.includes(L) ? sec('corps', 'Corporations ›', corpRows(true)) : ''}</div>`,
        top: (L !== 'B' ? readLine(d) : '') + gdActive(d)};
    }
    if(L === 'C'){   // C: a one-line read of the group, every phrase a filter; the full breakdowns behind three menu buttons
      const line = readLine(d);
      const dd = (k, label, val) => `<button type="button" class="gd-dd" data-gd-dd="${k}" aria-expanded="${G.dd === k}">${label}<b>${escapeHtml(val)}</b>${IT_CHEV}</button>`;
      const fv = G.fleet ? typeLabel(d.types.find(t => t.key === G.fleet) || {hull: 0, size: 'fleet'}) : 'Any', kv = G.vhull ? nm(G.vhull) : G.vclass || 'Anything', sv = G.mode === 'all' ? 'Any' : PD_SIZES.find(([v]) => v === G.mode)[1];
      let panel = '';
      if(G.dd === 'fleet') panel = `<div class="gd-ddp"><div class="gd-cols3">${d.types.map(t => fleetRow(t, tmax)).join('')}</div></div>`;
      if(G.dd === 'kill') panel = `<div class="gd-ddp"><div class="gd-cols2">${d.vcls.map(r => `<div>${classRow(r, cmax, false)}</div>`).join('')}</div></div>`;
      if(G.dd === 'size'){ const cnt = {all: d.F.length, solo: 0, small: 0, fleet: 0}; for(const f of d.F) cnt[f.size]++; panel = `<div class="gd-ddp"><div class="gd-cols3">${[['all', 'Any size'], ...PD_SIZES].map(([v, l]) => `<button type="button" class="gd-row" data-gd-mode="${v}" aria-pressed="${G.mode === v}"><span class="nm">${l}</span><span class="c"><b>${cnt[v]}</b> fights</span></button>`).join('')}</div></div>`; }
      return {top: `${line}<div class="gd-tools">${view}${dd('fleet', 'They bring', fv)}${dd('kill', 'They kill', kv)}${dd('size', 'Size', sv)}${pods}</div>${panel}${gdActive(d)}`};
    }
    // D: who kills what: their fleets down the side, the classes they kill across the top, kills in each cell; any cell, row or
    // column filters; a cell's hover names the hulls
    const cols = d.vcls.slice(0, 7), M = new Map();
    for(const f of d.F){ if(!f.type) continue; for(const k of f.kills){ const key = `${f.type}|${k.vcls}`, r = M.get(key) || {n: 0, h: new Map()}; r.n++; r.h.set(k.victim.ship_type_id, (r.h.get(k.victim.ship_type_id) || 0) + 1); M.set(key, r); } }
    const mmax = Math.max(1, ...[...M.values()].map(r => r.n));
    const rowsT = G.allTypes ? d.types : d.types.slice(0, 6);
    const cell = (t, c) => { const r = M.get(`${t.key}|${c.cls}`); if(!r) return `<td class="z" aria-label="none">·</td>`; const on = G.fleet === t.key && G.vclass === c.cls;
      return `<td><button type="button" class="gd-cell${on ? ' on' : ''}" data-gd-cell="${escapeHtml(`${t.key}|${c.cls}`)}" style="--h:${(0.12 + 0.6 * r.n / mmax).toFixed(2)}" title="${escapeHtml(`${typeLabel(t)} killed ${pdPl(r.n, c.cls)}: ${[...r.h].sort((a, b) => b[1] - a[1]).slice(0, 4).map(([h, n]) => `${nm(h)} ${n}`).join(', ')}. Press to show only these fights.`)}">${r.n}</button></td>`; };
    return {top: `<div class="gdl-d"><table class="gd-mx"><thead><tr><th class="lh"><span class="pd-dim">They bring ↓ · they kill →</span></th>${cols.map(c => `<th><button type="button" class="gd-colh" data-gd-vc="${escapeHtml(c.cls)}" aria-pressed="${G.vclass === c.cls}" title="${escapeHtml(`${c.cls}: ${pdPl(c.n, 'kill')}, ${paIsk(c.isk) || '0'} ISK`)}">${ico(c.top[0][0])}<span>${escapeHtml(c.cls)}</span><b>${c.n}</b></button></th>`).join('')}</tr></thead>
        <tbody>${rowsT.map(t => `<tr><th>${fleetRow(t, tmax)}</th>${cols.map(c => cell(t, c)).join('')}</tr>`).join('')}</tbody></table></div>
        <div class="gd-mxf pd-dim">${moreT}${d.vcls.length > 7 ? `${d.vcls.length - 7} more classes in the cells’ totals only · ` : ''}mostly ${mostly(d)}</div>${tools}${gdActive(d)}`};
  }
  function affRender(state){
    const box = document.getElementById('groupAff'); box.hidden = false;
    const g = G.g;
    if(state === 'load'){ box.innerHTML = '<div class="pr-msg pa-msg"><span class="busy-spin" aria-hidden="true"></span>Looking up the group…</div>'; return; }
    const {info, corps, zk} = G.info || {};
    const facts = [info.member_count ? `<span>Members <b>${info.member_count}</b></span>` : '', g.kind === 'alliance' && corps ? `<span>Corporations <b>${corps.length}</b></span>` : '',
      info.date_founded ? `<span>Founded <b>${new Date(info.date_founded).getUTCFullYear()}</b></span>` : ''].join('');
    const parent = g.kind === 'corporation' && info.alliance_id ? paAffOrgHtml('alliance', info.alliance_id, orgCache.get(`alliance:${info.alliance_id}`)) : '';
    let z = '';
    if(zk){
      const bar = (label, share, color, v) => `<div class="pa-bar"><span>${label}</span><span class="t" aria-hidden="true"><i style="flex:${share};background:${color}"></i><i style="flex:${100 - share};background:var(--line)"></i></span><span class="v">${v}</span></div>`;
      z = bar('Danger', zk.dangerRatio, 'var(--danger)', `<b>${zk.dangerRatio}%</b> dangerous`) + bar('Gang', 100 - zk.gangRatio, 'var(--amber)', `<b>${100 - zk.gangRatio}%</b> solo · gang ≈<b>${Math.round(zk.avgGangSize)}</b>`)
        + `<div class="pa-tot"><span>Kills <b>${zk.shipsDestroyed.toLocaleString('en-US')}</b></span><span>Losses <b>${zk.shipsLost.toLocaleString('en-US')}</b></span><span>ISK destroyed <b>${paIsk(zk.iskDestroyed)}</b></span></div>`;
    }
    box.innerHTML = `${paAffOrgHtml(g.kind, g.id, {name: g.name, ticker: g.ticker})}${parent}${facts ? `<div class="pa-facts">${facts}</div>` : ''}
      <div class="pa-zk-h"><span class="k">zKillboard, all time</span>${zkLinkHtml(`https://zkillboard.com/${g.kind}/${g.id}/`, `This ${g.kind}`)}</div>${z}${affCorps()}`;
  }
  // round 7: the corporations are navigation (each opens its own dossier), so they move to the side panel with the group's facts
  function affCorps(){
    const d = G.d; if(!d || G.layout === '6' || 'GHI'.includes(G.layout) || G.g.kind !== 'alliance' || !d.corps.size) return '';
    return `<div class="pa-zk-h"><span class="k" title="Corporations with a pilot on these kills, busiest first; the number is the kills they were on (one kill can count for several corporations)">Corporations · ${d.corps.size}${(G.info.corps || []).length ? ` of ${(G.info.corps || []).length}` : ''} on these kills</span></div>${corpRows(false)}`;
  }
  // the corporations seen on the kills, busiest first: each opens its own dossier (navigation, so the "›")
  function corpRows(inRail){
    const d = G.d; if(!d || G.g.kind !== 'alliance' || !d.corps.size) return '';
    const C = [...d.corps].sort((a, b) => b[1] - a[1]), N = G.allCorps ? C.length : 6, all = (G.info.corps || []).length, max = C[0][1];
    return `${inRail ? `<div class="gd-mostly pd-dim" title="Corporations with a pilot on these kills; one kill can count for several">${C.length}${all ? ` of ${all}` : ''} on these kills · each opens its own dossier</div>` : ''}<div class="gd-acorps">${C.slice(0, N).map(([id, n]) => `<button type="button" class="gd-row" data-gd-corp="${id}" title="Open ${escapeHtml(d.names.get(id) || '')} in the Group Analyzer"><span class="nm">${escapeHtml(d.names.get(id) || `corporation ${id}`)} ${orgTickerHtml('corporation', id)}</span>${share(n, max)}<span class="c"><b>${n}</b> ›</span></button>`).join('')}</div>
      ${C.length > 6 ? `<div class="sa-cmore"><button type="button" data-gd-corps="${G.allCorps ? 0 : 1}" aria-expanded="${!!G.allCorps}">${G.allCorps ? 'Show fewer corporations' : `Show ${C.length - 6} more corporations`}</button></div>` : ''}`;
  }
  // H: the group's facts as one strip (name, size, founded, zKillboard's danger and gang, all-time totals) in place of the side panel
  function idStrip(foot){
    const g = G.g, {info, corps, zk} = G.info || {};
    const mini = (share, color) => `<span class="gd-mini" aria-hidden="true"><i style="width:${share}%;background:${color}"></i></span>`;
    return `<div class="gd-id">${paAffOrgHtml(g.kind, g.id, {name: g.name, ticker: g.ticker})}
      <span class="f">${g.kind === 'alliance' && corps ? `<b>${corps.length}</b> corporations` : info.member_count ? `<b>${info.member_count}</b> members` : ''}${info.date_founded ? ` · founded <b>${new Date(info.date_founded).getUTCFullYear()}</b>` : ''}</span>
      ${zk ? `<span class="f">Danger ${mini(zk.dangerRatio, 'var(--danger)')}<b>${zk.dangerRatio}%</b></span><span class="f">Gang ${mini(100 - zk.gangRatio, 'var(--amber)')}<b>${100 - zk.gangRatio}%</b> solo · ≈<b>${Math.round(zk.avgGangSize)}</b></span><span class="f">All time <b>${zk.shipsDestroyed.toLocaleString('en-US')}</b> kills · <b>${zk.shipsLost.toLocaleString('en-US')}</b> losses</span>` : ''}
      ${zkLinkHtml(`https://zkillboard.com/${g.kind}/${g.id}/`, `This ${g.kind}`)}${foot ? `<div class="gd-id2">${foot}</div>` : ''}</div>`;
  }
  function crumb(){
    const c = document.getElementById('gdCrumb'), p = G.parent;
    c.hidden = !(p && G.g && G.g.kind === 'corporation');
    if(!c.hidden) c.innerHTML = `In <button type="button" data-gd-back="1">${escapeHtml(p.name || 'the alliance')}</button>`;
  }
  function mkCount(){ document.getElementById('gdMkN').textContent = `zKillboard lookups so far: ${window.__MKC.zkb}`; }
  // ---- presses ----
  panel.addEventListener('click', async (ev) => {
    const t = ev.target.closest('button'); if(!t) return;
    if(t.dataset.mkOpen){ const [kind, id] = t.dataset.mkOpen.split(':'); G.parent = null; openGroup({kind, id: Number(id)}, null); return; }
    if(t.id === 'gdEpBtn'){ const ep = document.getElementById('gdEp'); ep.hidden = !ep.hidden; t.setAttribute('aria-expanded', String(!ep.hidden)); if(!ep.hidden) epRender(); return; }
    if(t.id === 'groupBtn'){ const st = document.getElementById('groupStatus'); const g = await resolve(document.getElementById('groupName').value).catch(() => null); if(!g){ setStatus(st, 'No corporation or alliance by that name or link.', true); return; } G.parent = null; openGroup(g, null); return; }
    if(t.dataset.gdView){ G.view = t.dataset.gdView; G.open = null; render(); return; }
    if(t.dataset.gdMode){ G.mode = t.dataset.gdMode; if(G.layout === 'C') G.dd = null; render(); return; }
    if(t.dataset.gdType){ G.fleet = G.fleet === t.dataset.gdType ? null : t.dataset.gdType; G.view = 'fights'; G.open = null; if(G.layout === 'C') G.dd = null; render(); return; }
    if(t.dataset.gdHg){ const k = t.dataset.gdHg; if(G.hg.has(k)) G.hg.delete(k); else G.hg.add(k); render(); const b = panel.querySelector(`[data-gd-hg="${k}"]`); if(b) b.focus({preventScroll: true}); return; }
    if(t.dataset.gdHall){ const i = Number(t.dataset.gdHall), f = G.d.F[i], hs = [...new Set([...f.pilots.values()].map(p => p.hull))].map(h => `${i}:${h}`), all = hs.every(k => G.hg.has(k)); for(const k of hs) all ? G.hg.delete(k) : G.hg.add(k); render(); return; }
    if(t.dataset.gdVc){ G.vclass = G.vclass === t.dataset.gdVc ? null : t.dataset.gdVc; G.vhull = null; G.view = 'fights'; G.open = null; if(G.layout === 'C') G.dd = null; render(); return; }
    if(t.dataset.gdVh){ const h = Number(t.dataset.gdVh); G.vhull = G.vhull === h ? null : h; G.vclass = null; G.view = 'fights'; G.open = null; if(G.layout === 'C') G.dd = null; render(); return; }
    if(t.dataset.gdAllvk){ G.allVk = t.dataset.gdAllvk === '1'; render(); return; }
    if(t.dataset.mkLayout){ G.layout = t.dataset.mkLayout; G.dd = null; mkLayoutBtns(); render(); return; }
    if(t.dataset.gdX){ const k = t.dataset.gdX; if(k === 'mode') G.mode = 'all'; else G[k] = null; render(); return; }
    if(t.dataset.gdVkx){ const c = t.dataset.gdVkx; if(G.vkOpen.has(c)) G.vkOpen.delete(c); else G.vkOpen.add(c); render(); const b = panel.querySelector(`[data-gd-vkx="${CSS.escape(c)}"]`); if(b) b.focus({preventScroll: true}); return; }
    if(t.dataset.gdAlltypes){ G.allTypes = t.dataset.gdAlltypes === '1'; render(); return; }
    if(t.dataset.gdRail){ G.railOpen = !G.railOpen; render(); return; }
    if(t.dataset.gdRs){ const k = t.dataset.gdRs; if(G.railShut.has(k)) G.railShut.delete(k); else G.railShut.add(k); render(); return; }
    if(t.dataset.gdDd){ G.dd = G.dd === t.dataset.gdDd ? null : t.dataset.gdDd; render(); return; }
    if(t.dataset.gdCell){ const [ty, c] = t.dataset.gdCell.split('|'); const on = G.fleet === ty && G.vclass === c; G.fleet = on ? null : ty; G.vclass = on ? null : c; G.vhull = null; G.view = 'fights'; G.open = null; render(); return; }
    if(t.dataset.gdClear){ G.fleet = null; G.vclass = null; G.vhull = null; G.open = null; render(); return; }
    if(t.dataset.gdF){ const i = Number(t.dataset.gdF); G.open = G.open === i ? null : i; render(); return; }
    if(t.dataset.gdExp){ const k = `h${t.dataset.gdExp}`; G.open = G.open === k ? null : k; render(); return; }
    if(t.dataset.gdAllhulls){ G.allHulls = t.dataset.gdAllhulls === '1'; render(); return; }
    if(t.dataset.gdCorps){ G.allCorps = t.dataset.gdCorps === '1'; render(); return; }
    if(t.dataset.gdMorefights){ G.shownF += 10; render(); return; }
    if(t.dataset.gdOlder){ readOlder(); return; }
    if(t.dataset.gdMore){ const [k, id] = t.dataset.gdMore.split(':'); const m = k.startsWith('p') ? G.shownP : G.shownL; m[id] = k.endsWith('all') ? Infinity : (m[id] || (k === 'p' ? 8 : 6)) + 10; render(); return; }
    if(t.dataset.gdCorp){ const par = {kind: G.g.kind, id: G.g.id, name: G.g.name}; openGroup({kind: 'corporation', id: Number(t.dataset.gdCorp)}, par); return; }
    if(t.dataset.gdBack){ const p = G.parent; G.parent = null; openGroup({kind: p.kind, id: p.id}, null); return; }
    if(t.dataset.gdPilot){ toPilot(Number(t.dataset.gdPilot), t.dataset.gdHull ? Number(t.dataset.gdHull) : null); return; }
    if(t.dataset.gdFit){ toFit(Number(t.dataset.gdFit), Number(t.dataset.gdHull)); return; }
    if(t.dataset.gdFleet){ toFleet(G.d.F[Number(t.dataset.gdFleet)]); return; }
  });
  panel.addEventListener('change', async (ev) => {
    const t = ev.target; if(!t.matches('[data-gd-pods]')) return;
    G.pods = t.checked; G.open = null; await build(); if(G.vclass && !G.d.vcls.some(r => r.cls === G.vclass)) G.vclass = null; if(G.vhull && !G.d.vcls.some(r => r.hulls.has(G.vhull))) G.vhull = null; render(); const b = panel.querySelector('[data-gd-pods]'); if(b) b.focus({preventScroll: true});
  });
  document.getElementById('groupName').addEventListener('keydown', (e) => { if(e.key === 'Enter') document.getElementById('groupBtn').click(); });
  // Pilot Analyzer: as the System Analyzer's rows do (saOpenRow: the name, the hull, the dossier on that hull). MOCKUP: not run.
  function toPilot(id, hull){
    switchTab('pilot');
    document.getElementById('pilotName').value = who(id);
    document.getElementById('manualShip').value = hull ? nm(hull) : '';
    setStatus(document.getElementById('fitStatus'), `MOCKUP: from ${G.g.name}'s dossier. In the build this runs Analyze Pilot at once (as a System Analyzer row does): ${who(id)}${hull ? `, the dossier open on the ${nm(hull)}` : ''}.`);
  }
  // Fit Analyzer: the loss's fit as EFT (the page's fitToEftText), analyzed at once. MOCKUP: a made-up fit text, not analyzed.
  function toFit(kmId, hull){
    let l = null; for(const f of G.d.F){ l = f.losses.find(x => x.id === kmId); if(l) break; } if(!l) for(const h of G.d.hulls){ l = h.losses.find(x => x.id === kmId); if(l) break; }
    const fit = window.__MK.fits[nm(hull)];
    switchTab('fit');
    document.getElementById('fitAnalyzerInput').value = fit ? fit.replace(/^\[([^,]+), [^\]]*\]/, `[$1, ${who(l.pilot)} · ${day(l.t)}]`) : `[${nm(hull)}, ${who(l.pilot)} · ${day(l.t)}]`;
    setStatus(document.getElementById('fitAnalyzerStatus'), `MOCKUP: ${who(l.pilot)}'s ${nm(hull)} lost ${day(l.t)} (${G.g.name}). In the build the loss's own fit is read and analyzed at once.`);
  }
  // Fleet tab: the fight's kills as Intel opens them (itOpenKills: fkOpen with picks); Close comes back here. This one is the real tab.
  function toFleet(f){
    const P = f.kills.slice().sort((a, b) => b.t - a.t).map(k => ({id: k.id, hash: k.hash, km: k.km, name: G.d.names.get(k.victim.character_id) || '', ship: nm(k.victim.ship_type_id), sys: G.d.names.get(k.km.solar_system_id) || '', sysId: k.km.solar_system_id, ships: k.n, t: k.t, v: 'n', word: ['kn', 'Kill'], isk: (k.km.zkb && k.km.zkb.totalValue) || 0}));
    fkOpen(P[0].id, P[0].hash, null, null, {from: 'group', km: P[0].km, picks: P});
    fk.back = 'group';
  }
  // ---- where it opens from (round 1) ----
  function epRender(){
    const ep = document.getElementById('gdEp');
    const orgBtn = (kind, id, name, tk) => `<div class="pa-org"><span class="sa-logo${kind === 'corporation' ? ' corp' : ''}" aria-hidden="true"><span>${escapeHtml(tk)}</span></span><button type="button" class="nm" data-ep-open="${kind}:${id}" title="Open ${escapeHtml(name)} in the Group Analyzer">${escapeHtml(name)}<span class="tk">${kind === 'alliance' ? `&lt;${tk}&gt;` : `[${tk}]`}</span></button></div>`;
    const c1 = window.__MK.orgs['98300001'];
    const x = {id: 95300001, name: who2(95300001), side: 'hostile', corp: 98300001, alliance: 99300001};
    let chip = '';
    try{ chip = itPilotChip(x, {id: 'mk', pairs: new Map()}); }catch(e){ chip = `<span class="pd-dim">(chip unavailable)</span>`; }
    ep.innerHTML = `<h4>Where it opens from</h4><p>Your picks: the Pilot Analyzer’s corporation and alliance, a System Analyzer group, and a Feed ticker’s menu. Press any of them.</p><div>
      <section><div class="gd-line" style="margin:0 0 6px"><span class="k">Pilot Analyzer · beside the pilot</span></div>${orgBtn('corporation', 98300001, c1[1], c1[2])}${orgBtn('alliance', 99300001, 'Mockup Raiders', 'MKRD')}<p style="margin-top:8px">The names become buttons (today plain text).</p></section>
      <section><div class="gd-line" style="margin:0 0 6px"><span class="k">System Analyzer · a hostile group</span></div>
        <details class="sa-g" open><summary><span class="sa-logo" aria-hidden="true"><span>MKRD</span></span><span class="sa-gname"><span class="nm">Mockup Raiders <span class="tk">&lt;MKRD&gt;</span></span>${ctxHtml('2 corporations')}</span><span class="sa-gn">9</span><span class="sa-chev" aria-hidden="true">▶</span></summary>
        <div class="sa-gbody"><button type="button" class="gd-sa-open" data-ep-open="alliance:99300001">Open Mockup Raiders in the Group Analyzer ›</button>
        <div class="sa-corp"><span><button type="button" data-ep-open="corporation:98300001" title="Open in the Group Analyzer">${escapeHtml(c1[1])}</button> <span class="tk">[${c1[2]}]</span></span><span class="c">5</span></div></div></details>
        <p style="margin-top:8px">The heading still opens and closes the group (a button can’t sit inside it), so the link is the group’s first line; corporation names are buttons.</p></section>
      <section><div class="gd-line" style="margin:0 0 6px"><span class="k">Intel Feed · a pilot’s tickers</span></div><div class="gd-feed" id="gdFeedDemo">${chip}</div>
        <p style="margin-top:8px">Press a ticker: filters the Feed, as today. Right-click it (long press on a phone): a menu with Open in the Group Analyzer.</p></section></div>`;
    fillOrgTickers(ep);
  }
  const who2 = (id) => (window.__MK.pilots[id] || [])[0] || `pilot ${id}`;
  document.getElementById('gdEp').addEventListener('click', (ev) => {
    const t = ev.target.closest('[data-ep-open]');
    if(t){ const [kind, id] = t.dataset.epOpen.split(':'); G.parent = null; openGroup({kind, id: Number(id)}, null); return; }
    const g = ev.target.closest('[data-it-grp]');
    if(g && !menuJustOpened) note('MOCKUP: a plain press filters the Feed to that ticker, as today.');
    ev.preventDefault();
  });
  let menu = null, lp = null, menuJustOpened = false;
  const closeMenu = () => { if(menu){ menu.remove(); menu = null; } };
  function openMenu(b, x, y){
    closeMenu();
    const [kind, id] = b.dataset.itGrp.split(':'), o = window.__MK.orgs[id], tk = kind === 'alliance' ? `<${o[2]}>` : `[${o[2]}]`;
    menu = document.createElement('div'); menu.className = 'it-rp-menu gd-menu'; menu.setAttribute('role', 'menu'); menu.setAttribute('aria-label', o[1]);
    menu.innerHTML = `<div class="it-rp-mh"><b>${escapeHtml(o[1])}</b> <span class="d">${escapeHtml(tk)}</span></div><div class="it-rp-btns">
      <button type="button" role="menuitem" data-m="filter">Show only this ${kind} in the Feed<small>What a plain press does</small></button>
      <button type="button" role="menuitem" data-m="open">Open in the Group Analyzer<small>How ${escapeHtml(o[1])} fights, its pilots and fits</small></button></div>`;
    document.body.appendChild(menu);
    menu.style.left = Math.max(4, Math.min(innerWidth - menu.offsetWidth - 4, x)) + 'px'; menu.style.top = Math.max(4, Math.min(innerHeight - menu.offsetHeight - 4, y)) + 'px';
    menu.querySelector('button').focus();
    menu.addEventListener('click', (e) => { const m = e.target.closest('[data-m]'); if(!m) return; closeMenu(); if(m.dataset.m === 'open'){ G.parent = null; openGroup({kind, id: Number(id)}, null); } else note(`MOCKUP: the Feed filtered to ${tk}.`); });
    menuJustOpened = true; setTimeout(() => { menuJustOpened = false; }, 400);
  }
  document.addEventListener('pointerdown', (e) => { if(menu && !menu.contains(e.target)) closeMenu(); }, true);
  document.addEventListener('keydown', (e) => { if(e.key === 'Escape' && menu) closeMenu(); });
  const ep = document.getElementById('gdEp');
  ep.addEventListener('contextmenu', (e) => { const b = e.target.closest('[data-it-grp]'); if(!b) return; e.preventDefault(); openMenu(b, e.clientX, e.clientY); });
  ep.addEventListener('pointerdown', (e) => { const b = e.target.closest('[data-it-grp]'); if(!b || e.pointerType === 'mouse') return; clearTimeout(lp); lp = setTimeout(() => { const r = b.getBoundingClientRect(); openMenu(b, r.left, r.bottom + 4); }, 500); });
  ['pointerup', 'pointercancel'].forEach(k => ep.addEventListener(k, () => clearTimeout(lp)));
  function note(t){ const p = document.querySelector('#gdEp p'); if(p) p.textContent = t; }
  function mkLayoutBtns(){ panel.querySelectorAll('[data-mk-layout]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.mkLayout === G.layout))); }
  mkLayoutBtns();
  window.__gdOpen = openGroup;
})();
