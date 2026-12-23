// Triangulation | Bench fixtures for acoustic measurements. Dimensions in mm.
// Pick a single part for STL export. "layout" is the assembled preview.
// In the preview, translucent discs mark the desired sound-port centers.
// Set edge to 60 for a smaller array, then update the analysis spacing.
part = "layout"; // [layout,bar,base,cap,tray,link]
edge = 80; // [56:1:110]
case_x = 104; // [90:1:130]
case_y = 72;  // [60:1:100]
clearance = 0.30; // [0.15:0.05:0.60]
window_d = 9; // [6:0.5:10]
show_guides = true;
preview_bar = false;

/* [Hidden] */
$fn = 64;
t = 4;
eps = 0.05;
radius = edge/sqrt(3);
rise = edge*sqrt(2/3);
sites = [[-edge/2,-radius/2],[edge/2,-radius/2],[0,radius]];
stud = [5,9];
depth = 6;
wall = 1.8;
pitch = 24;
bolt_d = 3.5;
tray_x = case_x+10;
tray_y = case_y+18;
assert(edge>=56 && edge<=110);
assert(clearance>=0.15 && clearance<=0.6);
assert(window_d>=6 && window_d<=10);
assert(case_x>=90 && case_y>=60);
assert(part=="layout" || part=="bar" || part=="base" || part=="cap" || part=="tray" || part=="link");

module box2d(w,h,r=2) {
    hull() for(x=[-1,1], y=[-1,1])
        translate([x*(w/2-r),y*(h/2-r)]) circle(r=r);
}
module arm(p,q,w=13) {
    hull() for(site=[p,q]) translate(site) circle(d=w);
}
module pad_shape() { box2d(32,26,6); }
module pad_cut() {
    circle(d=window_d);
    for(s=[-1,1]) translate([0,s*9.5]) box2d(13,2.8,1.2);
}
module tab() { box2d(38,16,3); }
module holes() { for(x=[-12,12]) translate([x,0]) circle(d=bolt_d); }
module array(stereo=false) {
    loc=stereo ? [[-edge/2,0],[edge/2,0]] : sites;
    ytab=stereo ? 24 : radius+24;
    linear_extrude(height=t,convexity=8)
    difference(){
        union(){
            for(p=loc) {
                translate(p) pad_shape();
                arm([0,0],p);
            }
            if(!stereo) box2d(27,17,4);
            arm([0,0],[0,ytab],16);
            translate([0,ytab]) tab();
        }
        for(p=loc) translate(p) pad_cut();
        translate([0,ytab]) holes();
    }
    // Posts are integral to the base. Their tips set the height of the cap.
    if(!stereo) for(x=[-9,9])
        translate([x-stud[0]/2,-stud[1]/2,t-eps])
            cube([stud[0],stud[1],rise-t+eps]);
}
module cap(){
    // Print with the mic seat on the bed. Flip to fit over both posts.
    linear_extrude(height=t,convexity=6) difference(){ pad_shape(); pad_cut(); }
    for(x=[-9,9]) translate([x,0,t-eps]) linear_extrude(height=depth+eps)
        difference(){
            offset(delta=wall+clearance) square(stud,center=true);
            offset(delta=clearance) square(stud,center=true);
        }
}
module tray(){
    ytab=-tray_y/2-6;
    linear_extrude(height=t,convexity=8) difference(){
        union(){
            box2d(tray_x,tray_y,7);
            translate([0,ytab]) tab();
        }
        translate([0,ytab]) holes();
        // Four strap slots leave the side connectors unobstructed.
        for(s=[-1,1],d=[-1,1])
            translate([s*case_x*0.27,d*(case_y/2+3.5)]) box2d(12,3.6,1.6);
        box2d(case_x*0.54-18,case_y-12,4);
        for(s=[-1,1])
            translate([s*(case_x*0.385+3.5),0])
                box2d(case_x*0.23-11,case_y-12,3);
    }
}
module link(){
    linear_extrude(height=3,convexity=6) difference(){
        box2d(38,pitch+16,4);
        for(s=[-1,1]) translate([0,s*pitch/2]) holes();
        box2d(23,8,3);
    }
}
module guide(p,z){
    %translate([p[0],p[1],z]) color("orange") cylinder(d=16,h=1.6);
    %translate([p[0],p[1],z+1.6]) color("red") cylinder(d=2,h=1);
}
module layout(){
    ytab=preview_bar ? 24 : radius+24;
    tray_center=ytab+pitch+tray_y/2+6;
    color("#1f6371") array(preview_bar);
    if(!preview_bar)
        color("#e79545") translate([0,0,rise+t]) rotate([180,0,0]) cap();
    color("#33657d") translate([0,tray_center,0]) tray();
    color("#e79545") translate([0,ytab+pitch/2,t]) link();
    if(show_guides) {
        for(p=preview_bar ? [[-edge/2,0],[edge/2,0]] : sites) guide(p,t);
        if(!preview_bar) guide([0,0],rise+t);
        %translate([0,tray_center,t]) color("grey",0.4)
            linear_extrude(height=30) box2d(case_x,case_y,5);
    }
}
if(part=="layout") layout();
if(part=="bar") array(true);
if(part=="base") array(false);
if(part=="cap") cap();
if(part=="tray") tray();
if(part=="link") link();
