import FreeCAD as App
import Part
import Mesh
import math
import os

ROOT = '/home/tliao/Desktop/DCDC'
OUT_DIR = os.path.join(ROOT, 'Hardware', 'Mechanical')
DOC_PATH = os.path.join(ROOT, 'Rack3UFrontEnd.FCStd')
os.makedirs(OUT_DIR, exist_ok=True)
if 'Rack3UFrontEnd' in App.listDocuments():
    App.closeDocument('Rack3UFrontEnd')
doc = App.newDocument('Rack3UFrontEnd')


def feature(name, label, shape, group=None, color=(0.75, 0.75, 0.75), transparency=0):
    obj = doc.addObject('Part::Feature', name)
    obj.Label = label
    obj.Shape = shape
    if group:
        group.addObject(obj)
    obj.Visibility = True
    if obj.ViewObject:
        obj.ViewObject.ShapeColor = color
        obj.ViewObject.Transparency = transparency
    return obj


def box(x, y, z, dx, dy, dz):
    return Part.makeBox(dx, dy, dz, App.Vector(x, y, z))


def cyl_z(x, y, z, radius, length):
    return Part.makeCylinder(radius, length, App.Vector(x, y, z), App.Vector(0, 0, 1))


def hex_z(x, y, z, across_flats, length, bore=0):
    radius = across_flats / math.sqrt(3.0)
    points = [App.Vector(x + radius * math.cos(math.radians(60 * i)), y + radius * math.sin(math.radians(60 * i)), z) for i in range(6)]
    points.append(points[0])
    shape = Part.Face(Part.makePolygon(points)).extrude(App.Vector(0, 0, length))
    if bore:
        shape = shape.cut(cyl_z(x, y, z - 0.5, bore, length + 1.0))
    return shape


def capsule_z(x, y, z, overall_length, width, depth):
    radius = width / 2.0
    offset = overall_length / 2.0 - radius
    shape = box(x - offset, y - radius, z, 2.0 * offset, width, depth)
    shape = shape.fuse(cyl_z(x - offset, y, z, radius, depth))
    shape = shape.fuse(cyl_z(x + offset, y, z, radius, depth))
    return shape


sheet = doc.addObject('App::Part', 'RackSheetMetal')
sheet.Label = '2 mm 5052 Aluminum - SendCutSend Front'
carriers = doc.addObject('App::Part', 'RackPrintedCarriers')
carriers.Label = 'Printed Module Carriers - PETG or ABS'
modules = doc.addObject('App::Part', 'RackModulePlaceholders')
modules.Label = 'Four Module Front Envelopes'
hardware = doc.addObject('App::Part', 'RackHardware')
hardware.Label = 'Rack Carrier Screws and Thumbscrew Heads'
envelopes = doc.addObject('App::Part', 'RackEnvelope')
envelopes.Label = 'Rack Space Reference'

front = box(0, 0, 0, 482.6, 132.55, 2.0)
bay_x = [79.3, 253.3]
bay_y = [12.275, 70.275]
for x in bay_x:
    for y in bay_y:
        front = front.cut(box(x, y, -0.5, 150.0, 50.0, 3.0))
for x in [8.75, 473.85]:
    for y in [37.7, 94.85]:
        front = front.cut(capsule_z(x, y, -0.5, 14.7, 6.8, 3.0))


def carrier_shape(side):
    shape = box(-9, -12, 0, 18, 24, 20)
    if side == 'Left':
        shape = shape.fuse(box(-21, -12, 2.4, 12, 24, 17.6))
        mount_x = -16.0
    else:
        shape = shape.fuse(box(9, -12, 2.4, 12, 24, 17.6))
        mount_x = 16.0
    shape = shape.cut(box(-9, -8, 1.0, 18, 16, 1.4))
    shape = shape.cut(cyl_z(0, 0, -0.5, 2.25, 21.0))
    shape = shape.cut(hex_z(0, 0, 14.5, 7.0, 5.5, 2.0))
    for y in [-10.0, 10.0]:
        shape = shape.cut(cyl_z(mount_x, y, 1.9, 1.7, 6.5))
        shape = shape.cut(cyl_z(mount_x, y, 1.9, 2.1, 4.2))
    return shape.removeSplitter()


left_master = carrier_shape('Left')
right_master = carrier_shape('Right')
left_export = feature('Rack_Carrier_Left_Master', 'Left Carrier Master - Mirror Pair', left_master, carriers, (0.95, 0.55, 0.15))
right_export = feature('Rack_Carrier_Right_Master', 'Right Carrier Master - Mirror Pair', right_master, carriers, (0.95, 0.55, 0.15))
left_export.Visibility = False
right_export.Visibility = False

for bay_index, (x, y) in enumerate([(x, y) for x in bay_x for y in bay_y], 1):
    center_y = y + 25.0
    for side, thumb_x, master in [('Left', x + 8.5, left_master), ('Right', x + 141.5, right_master)]:
        shape = master.copy()
        shape.translate(App.Vector(thumb_x, center_y, 0))
        feature('Bay%d_%s_Carrier' % (bay_index, side), 'Bay %d %s Captive Blade Carrier' % (bay_index, side), shape, carriers, (0.95, 0.55, 0.15))
        direction = -1.0 if side == 'Left' else 1.0
        for dy in [-10.0, 10.0]:
            screw_x = thumb_x + direction * 16.0
            screw_y = center_y + dy
            front = front.cut(cyl_z(screw_x, screw_y, -0.5, 1.7, 3.0))
            cone = Part.makeCone(3.0, 1.7, 1.3, App.Vector(screw_x, screw_y, 0), App.Vector(0, 0, 1))
            front = front.cut(cone)
            screw = cyl_z(screw_x, screw_y, 0.0, 1.5, 8.0)
            screw = screw.fuse(Part.makeCone(3.0, 1.7, 1.3, App.Vector(screw_x, screw_y, 0), App.Vector(0, 0, 1)))
            feature('Bay%d_%s_M3_%s' % (bay_index, side, 'A' if dy < 0 else 'B'), 'M3 x 10 Flat Head Carrier Screw', screw, hardware, (0.65, 0.67, 0.7))

    panel = box(x + 1.0, y + 2.0, 1.0, 148.0, 46.0, 1.0)
    for fan_x in [44.0, 104.0]:
        panel = panel.cut(cyl_z(x + 1.0 + fan_x, y + 25.0, 0.5, 19.0, 2.0))
    for led_y in [7.0, 14.0, 21.0, 28.0, 35.0]:
        panel = panel.cut(cyl_z(x + 70.0, y + 2.0 + led_y, 0.5, 1.6, 2.0))
    for thumb_x in [x + 8.5, x + 141.5]:
        panel = panel.cut(cyl_z(thumb_x, center_y, 0.5, 4.5, 2.0))
        head = cyl_z(thumb_x, center_y, -8.0, 4.0, 8.0)
        feature('Bay%d_Thumb_%d' % (bay_index, 1 if thumb_x < x + 75 else 2), 'Captive M4 Thumbscrew Head', head, hardware, (0.35, 0.38, 0.42))
    feature('Bay%d_ModuleFront' % bay_index, 'Bay %d Module Front Placeholder' % bay_index, panel, modules, (0.65, 0.68, 0.72))

front = front.removeSplitter()
front_obj = feature('Rack_3U_Front_Panel', '19 inch 3U Front - 482.6 x 132.55 x 2 mm', front, sheet, (0.72, 0.75, 0.78))
front_obj.addProperty('App::PropertyString', 'Fabrication', 'Design')
front_obj.Fabrication = '2 mm 5052 aluminum; flat laser-cut plate; no countersunk sheet bends'
front_obj.addProperty('App::PropertyString', 'EarPattern', 'Design')
front_obj.EarPattern = '465.1 mm horizontal centers; slots 14.7 x 6.8 mm; vertical centers 37.70 and 94.85 mm'

rack_space = box(17.4625, 2.275, 2.0, 447.675, 128.0, 450.0)
space_obj = feature('Rack_Interior_Envelope', 'Reference Only - 447.675 W x 128 H x 450 D mm', rack_space, envelopes, (0.2, 0.5, 0.9), 88)
space_obj.Visibility = False
space_obj.addProperty('App::PropertyString', 'DepthCaveat', 'Design')
space_obj.DepthCaveat = 'Rack depth is not standardized; 450 mm module requires a measured cabinet with rear cable clearance'

for obj in [sheet, carriers, modules, hardware, envelopes]:
    obj.Visibility = True

doc.recompute()
for name, shape in [('Rack_Carrier_Left', left_master), ('Rack_Carrier_Right', right_master)]:
    if not shape.isValid() or len(shape.Solids) != 1:
        raise RuntimeError(name + ' is not one valid printable solid')
    temp = doc.addObject('Part::Feature', name + '_Export')
    temp.Shape = shape
    doc.recompute()
    Mesh.export([temp], os.path.join(OUT_DIR, name + '.stl'))
    doc.removeObject(temp.Name)
if not front_obj.Shape.isValid() or len(front_obj.Shape.Solids) != 1:
    raise RuntimeError('Rack front is not one valid solid')
doc.saveAs(DOC_PATH)
print('Saved', DOC_PATH)
print('Rack front valid', front_obj.Shape.isValid(), 'solids', len(front_obj.Shape.Solids), 'area', front_obj.Shape.Area)
print('Carrier left valid', left_master.isValid(), 'solids', len(left_master.Solids), 'volume', left_master.Volume)
print('Carrier right valid', right_master.isValid(), 'solids', len(right_master.Solids), 'volume', right_master.Volume)
print('Bay openings', len(bay_x) * len(bay_y), 'rack ear slots 4')
App.closeDocument(doc.Name)
