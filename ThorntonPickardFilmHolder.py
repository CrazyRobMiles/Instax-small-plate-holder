import FreeCAD as App
import Part
import Mesh
import FreeCADGui as Gui

print("Film Holder 1.0")
print("============== \n\n")

### PARAMETERS ###

## set this to the file path where you want the STL files to be written
## If set to None no files are written
mesh_file_output_path=r"D:\GitHub\Instax-small-plate-holder\stl\\TP-"

### PARAMETERS ###
#
#  All dimensions in mm
#

HOLDER_OUTER_WIDTH = 132.33
HOLDER_OUTER_DEPTH = 103.0
HOLDER_OUTER_HEIGHT = 19.5  # Need to make it slightly larger..

HOLDER_SLIDE_DEPTH = 2.2
HOLDER_TOP_HEIGHT = 4.1

HOLDER_RIGHT_TAB_WIDTH = 26.0
HOLDER_LEFT_TAB_WIDTH = 29.0

INSTAX_MARGIN = 0.5
INSTAX_WIDTH = 108.00 + INSTAX_MARGIN
INSTAX_DEPTH = 86.0 + INSTAX_MARGIN
INSTAX_HEIGHT = 0.62

GLASS_WIDTH = 108.0
GLASS_DEPTH = 81.0
GLASS_THICKNESS = 1.4

PLATE_HOLE_LEFT_MARGIN = 14.72

FITTING_HOLE_BOTTOM_RADIUS=2.1/2.0
FITTING_HOLE_TOP_RADIUS=5.3/2.0
FITTING_HOLE_GRIP_RADIUS = 1.9/2.0

LEFT_X_FITTING_HOLE_INSET = 3.0
RIGHT_X_FITTING_HOLE_INSET =3.0
Y_FITTING_HOLE_INSET = 2.65

FITTING_SLOT_OUTER_WIDTH=1.0
FITTING_SLOT_INNER_WIDTH=0.8
FITTING_SLOT_OUTER_HEIGHT=1.0
FITTING_SLOT_INNER_HEIGHT=0.8

FILM_PLANE_FROM_HOLDER_TOP=3.5

FLIM_RETAINING_CONE_TOP_RADIUS = 3.0
FLIM_RETAINING_CONE_BOTTOM_RADIUS = 0.5
FILM_RETAINING_CONE_CLEARANCE = 0.5
FILM_RETAINING_CONE_PAPER_MARGIN=1.0

### Display Management ###
##########################

def makeCenteredBox(width, height, depth, center=App.Vector(0, 0, 0)):
    box = Part.makeBox(width, height, depth)
    box.translate(App.Vector(
        center.x - width / 2,
        center.y - height / 2,
        center.z - depth / 2
    ))
    return box
    
def _tri_section_face(width, height, mirror=False):
    """
    Triangle in the YZ plane with x=0.
    Points are p0 (origin), p1 (base in Y), p2 (height in Z).
    """
    if not mirror:
        p0 = App.Vector(0, 0, 0)
        p1 = App.Vector(0, width, 0)
        p2 = App.Vector(0, 0, height)
    else:
        p0 = App.Vector(0, 0, 0)
        p1 = App.Vector(0, -width, 0)
        p2 = App.Vector(0, 0, height)

    wire = Part.makePolygon([p0, p1, p2, p0])
    return Part.Face(wire)

objectZPos = 0
objectGap = 10

def placeInLayer(objects):
    global objectZPos,objectGap
    for obj in objects:
        obj.translate(App.Vector(0,0,objectZPos))
    objectZPos=objectZPos-objectGap

if App.ActiveDocument==None:
    print("First Run - creating document")
    doc = App.newDocument("InstaxHolder")
    firstRun=True
else:
    print("Using existing document")
    doc = App.ActiveDocument
    firstRun=False

### FRONT FRAME ###
###################

print(f"Outer box width:{HOLDER_OUTER_WIDTH} depth:{HOLDER_OUTER_DEPTH} height:{HOLDER_OUTER_HEIGHT} top height:{HOLDER_TOP_HEIGHT}")

holder_top = makeCenteredBox(HOLDER_OUTER_WIDTH, HOLDER_OUTER_DEPTH+(2*HOLDER_SLIDE_DEPTH), HOLDER_TOP_HEIGHT)


holder_hole = makeCenteredBox(INSTAX_WIDTH, INSTAX_DEPTH, HOLDER_TOP_HEIGHT)

holder_hole.translate(App.Vector(
    -(HOLDER_OUTER_WIDTH-INSTAX_WIDTH)/2.0+PLATE_HOLE_LEFT_MARGIN,
    -(HOLDER_OUTER_DEPTH-INSTAX_DEPTH)/2.0+(HOLDER_OUTER_DEPTH-INSTAX_DEPTH)/2.0,
    0))

holder_top = holder_top.cut(holder_hole)

fitting_holes = []

left_hole_x = -(HOLDER_OUTER_WIDTH/2.0) + LEFT_X_FITTING_HOLE_INSET
bottom_hole_y = -(HOLDER_OUTER_DEPTH/2.0) + Y_FITTING_HOLE_INSET
fitting_holes.append((left_hole_x,bottom_hole_y))
top_hole_y = (HOLDER_OUTER_DEPTH/2.0) - Y_FITTING_HOLE_INSET
fitting_holes.append((left_hole_x,top_hole_y))
right_hole_x = (HOLDER_OUTER_WIDTH/2.0) - RIGHT_X_FITTING_HOLE_INSET
fitting_holes.append((right_hole_x,bottom_hole_y))
fitting_holes.append((right_hole_x,top_hole_y))
mid_hole_y = bottom_hole_y+(top_hole_y-bottom_hole_y)/3.0
fitting_holes.append((right_hole_x,mid_hole_y))
mid_hole_y = bottom_hole_y+(top_hole_y-bottom_hole_y)*2/3.0
fitting_holes.append((right_hole_x,mid_hole_y))


mid_hole_x = left_hole_x+(right_hole_x-left_hole_x)/3
fitting_holes.append((mid_hole_x,bottom_hole_y))
fitting_holes.append((mid_hole_x,top_hole_y))

mid_hole_x = left_hole_x+((right_hole_x-left_hole_x)*2)/3
fitting_holes.append((mid_hole_x,bottom_hole_y))
fitting_holes.append((mid_hole_x,top_hole_y))


for hole in fitting_holes:
    x,y=hole
    z = -HOLDER_TOP_HEIGHT/2.0
    cut_hole=Part.makeCone(FITTING_HOLE_BOTTOM_RADIUS,FITTING_HOLE_TOP_RADIUS,HOLDER_TOP_HEIGHT,
        App.Vector(x,y,z))
    holder_top=holder_top.cut(cut_hole)

holder_cut_width = HOLDER_OUTER_WIDTH - (HOLDER_RIGHT_TAB_WIDTH + HOLDER_LEFT_TAB_WIDTH)

holder_cut = makeCenteredBox(holder_cut_width,HOLDER_SLIDE_DEPTH,HOLDER_TOP_HEIGHT)

holder_cut.translate(App.Vector((HOLDER_RIGHT_TAB_WIDTH-HOLDER_LEFT_TAB_WIDTH)/2.0,HOLDER_OUTER_DEPTH/2.0+HOLDER_SLIDE_DEPTH/2.0,0))

holder_top=holder_top.cut(holder_cut)

holder_top.translate(App.Vector(0,0,100))

half_base_height = HOLDER_OUTER_HEIGHT/2 - HOLDER_TOP_HEIGHT


## DARK_SLIDE ##
################

DARK_SLIDE_DEPTH=94
DARK_SLIDE_HEIGHT=0.6
DARK_SLIDE_CLEARANCE = 0.25
DARK_SLIDE_CLIP_DEPTH = 10.0
DARK_SLIDE_CLIP_HEIGHT=6.0
DARK_SLIDE_CLIP_INSERT_WIDTH=10.0
DARK_SLIDE_STOP_INSET = 2.2
DARK_SLIDE_STOP_WIDTH = 1.0
DARK_SLIDE_STOP_HEIGHT = 1.0
DARK_SLIDE_STOP_MARGIN = 5.0
DARK_SLIDE_GRIP_HEIGHT = 1.0
DARK_SLIDE_CORNER_FILLET_RADIUS = 4.0

dark_slide_margin = (HOLDER_OUTER_DEPTH-DARK_SLIDE_DEPTH)/2.0

dark_slide_width = HOLDER_OUTER_WIDTH-dark_slide_margin

dark_slide_total_width=dark_slide_width+DARK_SLIDE_CLIP_INSERT_WIDTH

dark_slide = makeCenteredBox(dark_slide_total_width,DARK_SLIDE_DEPTH,DARK_SLIDE_HEIGHT)

edges_to_fillet = [
    0,2  # corner 1 (example indices)
]

selected_edges = [dark_slide.Edges[i] for i in edges_to_fillet]

# Apply fillet
dark_slide = dark_slide.makeFillet(DARK_SLIDE_CORNER_FILLET_RADIUS, selected_edges)


dark_slide_stop = makeCenteredBox(DARK_SLIDE_STOP_WIDTH,DARK_SLIDE_DEPTH-2*DARK_SLIDE_STOP_MARGIN,DARK_SLIDE_STOP_HEIGHT)
dark_slide_stop.translate(App.Vector(
    dark_slide_total_width/2.0-DARK_SLIDE_STOP_INSET-DARK_SLIDE_STOP_WIDTH/2.0,
    0,
    DARK_SLIDE_HEIGHT/2.0+DARK_SLIDE_STOP_HEIGHT/2.0))
    
dark_slide=dark_slide.fuse(dark_slide_stop)

grip_pos = App.Vector(
    -dark_slide_total_width/2.0+DARK_SLIDE_CLIP_INSERT_WIDTH/2.0,
    -DARK_SLIDE_DEPTH/2.0,
    DARK_SLIDE_HEIGHT/2.0)
    
grip_direction = App.Vector(0,1,0)

grip = Part.makeCylinder(
    DARK_SLIDE_GRIP_HEIGHT,
    DARK_SLIDE_DEPTH,
    grip_pos,
    grip_direction,
    90)
    
grip.rotate(grip_pos,App.Vector(0,1,0),-90)

dark_slide=dark_slide.fuse(grip)

top_dark_slide = dark_slide.copy()

bottom_dark_slide = dark_slide.copy()

grip.translate(App.Vector(2,0,0))

bottom_dark_slide=bottom_dark_slide.fuse(grip)

top_dark_slide.translate(App.Vector(-DARK_SLIDE_CLIP_INSERT_WIDTH/2-dark_slide_margin-DARK_SLIDE_CLEARANCE/2.0,0,0))
bottom_dark_slide.translate(App.Vector(-DARK_SLIDE_CLIP_INSERT_WIDTH/2-dark_slide_margin-DARK_SLIDE_CLEARANCE/2.0,0,0))


## DARK SLIDE CUTOUT ##
#######################

dark_slide_cut_width = dark_slide_width+2*DARK_SLIDE_CLEARANCE
dark_slide_cut_depth = DARK_SLIDE_DEPTH+(2*DARK_SLIDE_CLEARANCE)

dark_slide_cut = makeCenteredBox(dark_slide_width,dark_slide_cut_depth,DARK_SLIDE_HEIGHT)

dark_slide_cut.translate(App.Vector(
    -(HOLDER_OUTER_WIDTH-dark_slide_cut_width)/2.0-dark_slide_margin/2,
    -(HOLDER_OUTER_DEPTH-DARK_SLIDE_DEPTH)/2.0+(HOLDER_OUTER_DEPTH-DARK_SLIDE_DEPTH)/2.0,
    (half_base_height-DARK_SLIDE_HEIGHT)/2))


## INSTAX FILM SHEET ##
#######################

instax_sheet = makeCenteredBox(INSTAX_WIDTH, INSTAX_DEPTH, INSTAX_HEIGHT)
instax_sheet.translate(App.Vector(
    -(HOLDER_OUTER_WIDTH-INSTAX_WIDTH)/2.0+PLATE_HOLE_LEFT_MARGIN,
    -(HOLDER_OUTER_DEPTH-INSTAX_DEPTH)/2.0+(HOLDER_OUTER_DEPTH-INSTAX_DEPTH)/2.0,
    0))


instax_sheet.translate(App.Vector(0,0,90))

## HALF BASE ##
###############

print(f"Half base height:{half_base_height}")

half_base = makeCenteredBox(HOLDER_OUTER_WIDTH, HOLDER_OUTER_DEPTH, half_base_height)

half_base = half_base.cut(dark_slide_cut)

base_cut_height = FILM_PLANE_FROM_HOLDER_TOP + INSTAX_HEIGHT

half_base_cut = makeCenteredBox(INSTAX_WIDTH, INSTAX_DEPTH, base_cut_height)
half_base_cut.translate(App.Vector(
    -(HOLDER_OUTER_WIDTH-INSTAX_WIDTH)/2.0+PLATE_HOLE_LEFT_MARGIN,
    0,
    (half_base_height-base_cut_height)/2.0))
    
half_base = half_base.cut(half_base_cut)

film_retainer_height=base_cut_height-DARK_SLIDE_HEIGHT-FILM_RETAINING_CONE_CLEARANCE-(INSTAX_HEIGHT+FILM_RETAINING_CONE_PAPER_MARGIN)
film_retainer_y=-INSTAX_DEPTH/2.0
film_retainer_z=-base_cut_height/2.0+INSTAX_HEIGHT+FILM_RETAINING_CONE_PAPER_MARGIN

right_film_retainer=Part.makeCone(FLIM_RETAINING_CONE_BOTTOM_RADIUS,FLIM_RETAINING_CONE_TOP_RADIUS,film_retainer_height,
        App.Vector(
            0,
            film_retainer_y,
            film_retainer_z),
        App.Vector(0,0,1),
        180)

half_base = half_base.fuse(right_film_retainer)

left_film_retainer = right_film_retainer.copy()

right_film_retainer.translate(-App.Vector(INSTAX_WIDTH/4.0))

half_base = half_base.fuse(right_film_retainer)

left_film_retainer.rotate(App.Vector(0,0,0),App.Vector(0,0,1),180)

half_base = half_base.fuse(left_film_retainer)

left_film_retainer.translate(-App.Vector(INSTAX_WIDTH/4.0))

half_base = half_base.fuse(left_film_retainer)

top_base = half_base.copy()
bottom_base = half_base.copy()

for hole in fitting_holes:
    x,y=hole
    z = half_base_height/2.0-half_base_height
    cut_hole=Part.makeCylinder(FITTING_HOLE_GRIP_RADIUS,half_base_height,
        App.Vector(x,y,z))
    top_base=top_base.cut(cut_hole)
    cut_hole=Part.makeCylinder(FITTING_HOLE_BOTTOM_RADIUS,half_base_height,
        App.Vector(x,y,z))
    bottom_base=bottom_base.cut(cut_hole)


top_dark_slide.translate(App.Vector(0,0,95))
bottom_dark_slide.translate(App.Vector(0,0,90))
top_base.translate(App.Vector(0,0,80))
bottom_base.translate(App.Vector(0,0,70))

### DISPLAY ###
###############

def get_object(type, name):
    obj = App.ActiveDocument.getObject(name)
    if obj == None:
        obj = doc.addObject(type,name)
    return obj

holder_obj = get_object("Part::Feature", "Holder_Top")
holder_obj.ViewObject.ShapeColor = (0.10, 0.60, 1.00)   # fill colour
holder_obj.Shape = holder_top

top_dark_slide_obj = get_object("Part::Feature", "Top Dark_Slide")
top_dark_slide_obj.ViewObject.ShapeColor = (0.10, 0.10, 0.10)   # fill colour
top_dark_slide_obj.Shape = top_dark_slide

bottom_dark_slide_obj = get_object("Part::Feature", "Bottom Dark_Slide")
bottom_dark_slide_obj.ViewObject.ShapeColor = (0.10, 0.10, 0.10)   # fill colour
bottom_dark_slide_obj.Shape = bottom_dark_slide

instax_obj = get_object("Part::Feature", "Instax_Sheet")
instax_obj.ViewObject.ShapeColor = (0.80, 0.80, 0.80)   # fill colour
instax_obj.Shape = instax_sheet

top_base_obj = get_object("Part::Feature", "Top_Base")
top_base_obj.ViewObject.ShapeColor = (0.60, 0.10, 0.10)   # fill colour
top_base_obj.Shape = top_base

bottom_base_obj = get_object("Part::Feature", "Bottom_Base")
bottom_base_obj.ViewObject.ShapeColor = (0.60, 0.10, 0.60)   # fill colour
bottom_base_obj.Shape = bottom_base

if mesh_file_output_path != None:
    Mesh.export([top_dark_slide_obj], mesh_file_output_path+ u"TopDarkSlide.stl")
    Mesh.export([bottom_dark_slide_obj], mesh_file_output_path+ u"BottomDarkSlide.stl")
    Mesh.export([holder_obj], mesh_file_output_path+ u"HolderTop.stl")
    Mesh.export([top_base_obj], mesh_file_output_path+u"TopBase.stl")
    Mesh.export([bottom_base_obj], mesh_file_output_path+u"BottomBase.stl")

if firstRun:
	Gui.ActiveDocument.ActiveView.fitAll()

