// VideoPad case — SolidCraft run_script source. Frame: X = PCB layout x, Y = -layout y (back = +Y), Z = 0 at PCB top.
// Geometry comes from hardware/v1-4layers/pcb/tools/layout.py (keys, holes, wheel). Bodies: TopShell, Tray, MagnetCap, Knob.
const bx=(n,l,w,h,c,op,t)=>solid.box(Object.assign({length:l,width:w,height:h,center:c,operation:op,name:n},t?{targets:[t]}:{}));
const cy=(n,d,h,b,op,t)=>solid.cylinder(Object.assign({diameter:d,height:h,base:b,operation:op,name:n},t?{targets:[t]}:{}));
const P={wall:3,gap:0.5,frame_top:9,plate_top:5,plate_t:1.5,sw_cut:14,split:-4,corner_r:6,front_bottom:-10.1,open_margin:0.5,dish_d:64,dish_floor:4,dish_under:2.2,boss_od:16,brg_od:12,brg_seat:9.6,brg_top:17.6,ledge_d:10.4,insert_d:4,insert_depth:6,screw_cb_top:-7};
for (const k in P) parameters.add({name:k, expression:`${P[k]} mm`});
parameters.add({name:"tilt", expression:"5 deg"});
const T="TopShell";
// ---------- TOP SHELL ----------
solid.box({length:227.5,width:162.3,height:"frame_top - split",center:[95.725,-42.125,"(frame_top + split)/2"],operation:"new",body_name:T,name:"TopBlock"},{expect:{bodies:1}});
[[-18.025,-123.275],[209.475,-123.275],[-18.025,39.025],[209.475,39.025]].forEach((c,i)=>solid.fillet({edges:[[c[0],c[1],2.5]],radius:"corner_r",name:"TopCorner"+i}));
bx("PcbCavity",221.5,156.3,4.0,[95.725,-42.125,-2.0],"cut",T);
const CL=[[57.15,38.1,19.05,-9.525],[57.15,76.2,19.05,-76.675],[76.2,38.1,95.725,-9.525],[76.2,76.2,95.725,-76.675],[57.15,38.1,172.4,-9.525]];
CL.forEach((c,i)=>{
  bx("UnderPocket"+i,c[0],c[1],"plate_top - plate_t + 0.01",[c[2],c[3],"(plate_top - plate_t)/2 - 0.005"],"cut",T);
  bx("KeyOpening"+i,`${c[0]} mm + 2*open_margin`,`${c[1]} mm + 2*open_margin`,"frame_top - plate_top + 1",[c[2],c[3],"(frame_top + plate_top + 1)/2"],"cut",T);
});
const SW=[[0,0],[19.05,0],[38.1,0],[0,-19.05],[19.05,-19.05],[38.1,-19.05],[4.7625,-48.1],[33.3375,-48.1],[0,-67.15],[19.05,-67.15],[38.1,-67.15],[0,-86.2],[19.05,-86.2],[38.1,-86.2],[0,-105.25],[19.05,-105.25],[38.1,-105.25],[67.15,0],[86.2,0],[105.25,0],[124.3,0],[67.15,-19.05],[86.2,-19.05],[105.25,-19.05],[124.3,-19.05],[67.15,-48.1],[86.2,-48.1],[105.25,-48.1],[124.3,-48.1],[67.15,-67.15],[86.2,-67.15],[105.25,-67.15],[124.3,-67.15],[67.15,-86.2],[86.2,-86.2],[105.25,-86.2],[124.3,-86.2],[83.81875,-105.25],[121.91875,-105.25],[158.1125,0],[186.6875,0],[153.35,-19.05],[172.4,-19.05],[191.45,-19.05]];
check(SW.length===44,"44 switches");
SW.forEach((p,i)=>bx("Sw"+(i+1),"sw_cut","sw_cut",3,[p[0],p[1],"plate_top - plate_t/2"],"cut",T));
bx("StabL",7.2,16.5,3,[71.88075,-104.615,"plate_top - plate_t/2"],"cut",T);
bx("StabR",7.2,16.5,3,[95.75675,-104.615,"plate_top - plate_t/2"],"cut",T);
bx("BackHollow",221.5,23.0,6.5,[95.725,24.525,3.25],"cut",T);
bx("WheelHollow",59.65,81.7,6.5,[176.65,-79.425,3.25],"cut",T);
const HO=[[52.625,21.525],[138.825,21.525],[196.975,21.525],[52.625,-33.575],[138.825,-33.575],[19.05,-33.575],[95.725,-33.575],[52.625,-105.25],[138.825,-105.25],[196.975,-112.775],[196.975,-37.575]];
[0,1,2,9,10].forEach(i=>cy("InsertBoss"+(i+1),10,"frame_top - 0.01",[HO[i][0],HO[i][1],0],"join",T));
const W=[172.4,-76.675];
cy("Dish","dish_d","frame_top - dish_floor + 1",[W[0],W[1],"dish_floor"],"cut",T);
cy("DishWallOuter","dish_d + 4 mm","frame_top - dish_under",[W[0],W[1],"dish_under"],"join",T);
cy("DishRecut","dish_d","frame_top - dish_floor + 1",[W[0],W[1],"dish_floor"],"cut",T);
cy("BearingBoss","boss_od","brg_top - dish_floor + 0.01",[W[0],W[1],"dish_floor - 0.01"],"join",T);
cy("BearingBore","brg_od","brg_top - brg_seat + 1",[W[0],W[1],"brg_seat"],"cut",T);
cy("LedgeBore","ledge_d","brg_seat + 0.5",[W[0],W[1],-0.5],"cut",T);
HO.forEach((h,i)=>cy("Insert"+(i+1),"insert_d","insert_depth",[h[0],h[1],-0.01],"cut",T));
bx("UsbOpening",8,13.5,9.5,[-16.025,21.525,-3.9],"cut",T);
expect({bodies:1});
// ---------- TRAY ----------
const t5=Math.tan(5*Math.PI/180); const zb=(y)=>-10.1-(y+123.275)*t5;
sketch.create({plane:"YZ",name:"TraySide"});
sketch.line({points:[[-123.275,-4],[39.025,-4],[39.025,zb(39.025)],[-123.275,zb(-123.275)]],closed:true});
sketch.finish({});
solid.extrude({sketch:"TraySide",distance:227.5,direction:"symmetric",start_offset:95.725,operation:"new",body_name:"Tray",name:"TrayBody"});
[[-18.025,-123.275],[209.475,-123.275],[-18.025,39.025],[209.475,39.025]].forEach((c,i)=>solid.fillet({edges:[[c[0],c[1],-5.0]],radius:"corner_r",name:"TrayCorner"+i}));
solid.shell({faces:[[95.725,-42.125,-4.0]],thickness:"wall",name:"TrayShell"});
HO.forEach((h,i)=>{const zf=zb(h[1]);
  cy("Standoff"+(i+1),10,-1.6-(zf+0.5),[h[0],h[1],zf+0.5],"join","Tray");
  cy("ScrewHole"+(i+1),3.4,40,[h[0],h[1],zf-5],"cut","Tray");
  cy("ScrewCb"+(i+1),6.5,(P.screw_cb_top-(zf-5)),[h[0],h[1],zf-5],"cut","Tray");});
bx("UsbOpeningTray",8,13.5,9.5,[-16.025,21.525,-3.9],"cut","Tray");
bx("BootselAccess",6,12,12,[-2.1,21.525,zb(21.525)+1],"cut","Tray");
// ---------- MAGNET CAP (holds 6x2.5 mm diametric magnet 0.75 mm above the AS5600) ----------
solid.cylinder({diameter:9.6,height:6.6,base:[W[0],W[1],2.5],operation:"new",body_name:"MagnetCap",name:"CapBody"});
cy("CapCollar",7.0,0.5,[W[0],W[1],9.1],"join","MagnetCap");
cy("MagnetPocket",6.1,2.75,[W[0],W[1],2.49],"cut","MagnetCap");
cy("CapShaftBore",5.95,3.7,[W[0],W[1],6.0],"cut","MagnetCap");
// ---------- KNOB (Ø58, weight cavity for 5 DIN 9021 M16 washers, 17 x 50 x 3; the hub centres the first one) ----------
solid.cylinder({diameter:58,height:21.2,base:[W[0],W[1],4.8],operation:"new",body_name:"Knob",name:"KnobBody"});
cy("KnobCavity",50.6,17.2,[W[0],W[1],4.79],"cut","Knob");
cy("KnobHub",16.6,4.0,[W[0],W[1],18.1],"join","Knob");
cy("KnobCollar",7.0,0.5,[W[0],W[1],17.6],"join","Knob");
cy("KnobShaftBore",5.95,6.4,[W[0],W[1],17.59],"cut","Knob");
solid.fillet({edges:[[W[0]+29,W[1],26]],radius:3,name:"KnobTopEdge"});
cy("FingerDimple",13,1.2,[W[0]+17,W[1],24.8],"cut","Knob");
expect({bodies:4});
