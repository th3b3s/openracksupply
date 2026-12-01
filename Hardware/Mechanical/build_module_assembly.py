import FreeCAD as App
import Part
import Mesh
import Sketcher
import math
import os

ROOT = '/home/tliao/Desktop/DCDC'
DOC_PATH = os.path.join(ROOT, 'Unnamed_HexGrille.FCStd')
OUT_DIR = os.path.join(ROOT, 'Hardware', 'Mechanical')
os.makedirs(OUT_DIR, exist_ok=True)

doc = App.openDocument(DOC_PATH)


def remove_tree(obj):
    if hasattr(obj, 'Group'):
        for child in list(obj.Group):
            remove_tree(child)
    doc.removeObject(obj.Name)


for name in ['PrintedParts', 'ModuleHardware', 'DCDC_Underside', 'DCDC_Downstream', 'IndicatorElectronics']:
    obj = doc.getObject(name)
    if obj:
        remove_tree(obj)


def feature(name, label, shape, group, color=(0.75, 0.75, 0.75), transparency=0):
    obj = doc.addObject('Part::Feature', name)
    obj.Label = label
    obj.Shape = shape
    group.addObject(obj)
    obj.Visibility = True
    if obj.ViewObject:
        obj.ViewObject.ShapeColor = color
        obj.ViewObject.Transparency = transparency
    return obj


def box(x, y, z, dx, dy, dz):
    return Part.makeBox(dx, dy, dz, App.Vector(x, y, z))


def chamfered_plate(x, y, z, dx, dy, dz, chamfer):
    points = [
        App.Vector(x + chamfer, y, z), App.Vector(x + dx - chamfer, y, z),
        App.Vector(x + dx, y + chamfer, z), App.Vector(x + dx, y + dy - chamfer, z),
        App.Vector(x + dx - chamfer, y + dy, z), App.Vector(x + chamfer, y + dy, z),
        App.Vector(x, y + dy - chamfer, z), App.Vector(x, y + chamfer, z),
    ]
    points.append(points[0])
    return Part.Face(Part.makePolygon(points)).extrude(App.Vector(0, 0, dz))


def cyl_x(x, y, z, radius, length):
    return Part.makeCylinder(radius, length, App.Vector(x, y, z), App.Vector(1, 0, 0))


def cyl_z(x, y, z, radius, length):
    return Part.makeCylinder(radius, length, App.Vector(x, y, z), App.Vector(0, 0, 1))


def hex_x(x, y, z, across_flats, length, bore=0):
    radius = across_flats / math.sqrt(3.0)
    points = [App.Vector(x, y + radius * math.cos(math.radians(60 * i)), z + radius * math.sin(math.radians(60 * i))) for i in range(6)]
    points.append(points[0])
    face = Part.Face(Part.makePolygon(points))
    shape = face.extrude(App.Vector(length, 0, 0))
    if bore:
        shape = shape.cut(cyl_x(x - 0.5, y, z, bore, length + 1.0))
    return shape


def hex_z(x, y, z, across_flats, length, bore=0):
    radius = across_flats / math.sqrt(3.0)
    points = [App.Vector(x + radius * math.cos(math.radians(60 * i)), y + radius * math.sin(math.radians(60 * i)), z) for i in range(6)]
    points.append(points[0])
    face = Part.Face(Part.makePolygon(points))
    shape = face.extrude(App.Vector(0, 0, length))
    if bore:
        shape = shape.cut(cyl_z(x, y, z - 0.5, bore, length + 1.0))
    return shape


doc.getObject('Part').Placement = App.Placement(App.Vector(32.0, 0, 0), App.Rotation())

fan_centers = [(29.0, 23.251625), (89.0, 23.251625)]
fan_mounts = []
for yc, zc in fan_centers:
    for dy in [-16.0, 16.0]:
        for dz in [-16.0, 16.0]:
            fan_mounts.append((yc + dy, zc + dz))

sketch = doc.getObject('Sketch002')
for index in range(sketch.GeometryCount - 1, 9, -1):
    sketch.delGeometry(index)
panel_keepouts = [(y, z, 1.75) for y, z in fan_mounts]
panel_keepouts += [(39.67, 41.5, 2.0), (99.67, 41.5, 2.0)]
panel_keepouts += [(y, z, 1.7) for y in [55.0, 63.0] for z in [4.3, 42.5]]
geometry = [Part.Circle(App.Vector(y, z, 0), App.Vector(0, 0, 1), r) for y, z, r in panel_keepouts]
across_flats = 4.5
web = 1.0
radius = across_flats / math.sqrt(3.0)
column_pitch = 1.5 * radius * ((across_flats + web) / across_flats)
row_pitch = across_flats + web
hex_centers = []
for y_min, y_max, y_center in [(10.0, 48.0, 29.0), (70.0, 108.0, 89.0)]:
    for column in range(-12, 13):
        y = y_center + column * column_pitch
        z_offset = (abs(column) % 2) * row_pitch / 2.0
        for row in range(-10, 11):
            z = 23.5 + row * row_pitch + z_offset
            points = [App.Vector(y + radius * math.cos(math.radians(60 * n)), z + radius * math.sin(math.radians(60 * n)), 0) for n in range(6)]
            inside = all(y_min - 1e-7 <= p.x <= y_max + 1e-7 and 7.0 - 1e-7 <= p.y <= 40.0 + 1e-7 for p in points)
            clear_of_mounts = all(math.hypot(y - my, z - mz) >= radius + keepout_radius + web for my, mz, keepout_radius in panel_keepouts)
            if inside and clear_of_mounts:
                for n in range(6):
                    geometry.append(Part.LineSegment(points[n], points[(n + 1) % 6]))
                hex_centers.append((y, z))
for z in [9.0, 16.0, 23.0, 30.0, 37.0]:
    geometry.append(Part.Circle(App.Vector(54.0, z, 0), App.Vector(0, 0, 1), 1.6))
sketch.addGeometry(geometry, False)
sketch.Label = 'FrontPanel_FanMounts_HexGrille_5LED'
doc.recompute()

mount_positions = [(320.0, 12.0, 1.75), (320.0, 106.0, 1.75), (300.0, 12.0, 2.25), (300.0, 106.0, 2.25), (440.0, 12.0, 1.75), (440.0, 106.0, 1.75)]
body = doc.getObject('Body')
for existing in reversed(list(body.Group)):
    if existing.Name.startswith('PSU_Countersink_') or existing.Name in ['PSU_Mount_Pocket', 'PSU_Mount_Sketch']:
        if body.Tip == existing:
            body.Tip = existing.BaseFeature
        doc.removeObject(existing.Name)
old_sketch = doc.getObject('UndersideMountSketch')
old_pocket = doc.getObject('UndersideMountPocket')
if old_pocket:
    body.Tip = doc.getObject('Pocket')
    doc.removeObject(old_pocket.Name)
if old_sketch:
    doc.removeObject(old_sketch.Name)
mount_sketch = body.newObject('Sketcher::SketchObject', 'UndersideMountSketch')
mount_sketch.Label = 'Downstream DCDC and Shroud Mounting Pattern'
mount_sketch.Placement = App.Placement(App.Vector(0, 0, 1), App.Rotation())
mount_sketch.addGeometry([Part.Circle(App.Vector(x, y, 0), App.Vector(0, 0, 1), r) for x, y, r in mount_positions], False)
mount_pocket = body.newObject('PartDesign::Pocket', 'UndersideMountPocket')
mount_pocket.Label = 'Tray Mounting Holes'
mount_pocket.Profile = mount_sketch
mount_pocket.Length = 3.0
mount_pocket.Refine = True
body.Tip = mount_pocket
doc.recompute()
if not mount_pocket.Shape.isValid() or len(mount_pocket.Shape.Solids) != 1:
    raise RuntimeError('Tray mounting pocket failed')

psu_mounts = [(x, y) for x in [50.2, 165.77, 185.2, 300.77] for y in [26.65, 91.42]]
psu_sketch = body.newObject('Sketcher::SketchObject', 'PSU_Mount_Sketch')
psu_sketch.Label = 'Mean Well EPP-500 Mounting Pattern'
psu_sketch.Placement = App.Placement(App.Vector(0, 0, 1), App.Rotation())
psu_sketch.addGeometry([Part.Circle(App.Vector(x, y, 0), App.Vector(0, 0, 1), 1.75) for x, y in psu_mounts], False)
psu_pocket = body.newObject('PartDesign::Pocket', 'PSU_Mount_Pocket')
psu_pocket.Label = 'Eight PSU Through Holes'
psu_pocket.Profile = psu_sketch
psu_pocket.Length = 3.0
psu_pocket.Refine = True
body.Tip = psu_pocket
doc.recompute()
for index, (x, y) in enumerate(psu_mounts, 1):
    countersink = body.newObject('PartDesign::SubtractiveCone', 'PSU_Countersink_%02d' % index)
    countersink.Label = 'PSU Underside 90-degree Partial Countersink %02d' % index
    countersink.Radius1 = 2.35
    countersink.Radius2 = 1.75
    countersink.Height = 0.6
    countersink.Placement = App.Placement(App.Vector(x, y, 0), App.Rotation())
    countersink.Refine = True
    body.Tip = countersink
doc.recompute()
if not body.Shape.isValid() or len(body.Shape.Solids) != 1:
    raise RuntimeError('PSU mounting/countersink features failed')

printed = doc.addObject('App::Part', 'PrintedParts')
printed.Label = '3D Printed Parts - PETG or ABS'
hardware = doc.addObject('App::Part', 'ModuleHardware')
hardware.Label = 'McMaster-Carr Hardware - see BOM'
downstream = doc.addObject('App::Part', 'DCDC_Downstream')
downstream.Label = 'DCDC Downstream Envelope - Future Board'
electronics = doc.addObject('App::Part', 'IndicatorElectronics')
electronics.Label = 'Indicator Electronics - Mouser / Kingbright / Samtec'

ring_shapes = []
for yc, zc in fan_centers:
    ring = box(33.0, yc - 21.25, zc - 21.25, 3.0, 42.5, 42.5)
    ring = ring.cut(cyl_x(32.5, yc, zc, 19.0, 4.0))
    for my, mz in fan_mounts:
        if abs(my - yc) < 20 and abs(mz - zc) < 20:
            ring = ring.cut(cyl_x(32.5, my, mz, 1.75, 4.0))
    ring_shapes.append(ring)

walls = [
    box(36.0, 5.0, 1.0, 276.0, 3.0, 43.5),
    box(36.0, 110.0, 1.0, 276.0, 3.0, 43.5),
    box(36.0, 16.25, 1.0, 276.0, 2.0, 43.5),
    box(36.0, 100.25, 1.0, 276.0, 2.0, 43.5),
    box(36.0, 5.0, 44.5, 276.0, 108.0, 3.0),
    box(290.0, 0.0, 1.0, 22.0, 18.25, 4.0),
    box(290.0, 100.25, 1.0, 22.0, 17.75, 4.0),
]
shroud_shape = ring_shapes[0].fuse(ring_shapes[1])
for wall in walls:
    shroud_shape = shroud_shape.fuse(wall)
for x in [80.0, 160.0, 240.0]:
    shroud_shape = shroud_shape.cut(box(x, 9.0, 43.5, 25.0, 7.0, 5.0))
    shroud_shape = shroud_shape.cut(box(x, 103.0, 43.5, 25.0, 7.0, 5.0))
for y, z in fan_mounts:
    shroud_shape = shroud_shape.cut(cyl_x(36.0, y, z, 4.6, 1.2))
    shroud_shape = shroud_shape.cut(cyl_x(37.0, y, z, 3.3, 5.0))
for y in [12.0, 106.0]:
    shroud_shape = shroud_shape.cut(cyl_z(300.0, y, 0.0, 2.25, 7.0))
    cone = Part.makeCone(2.25, 4.2, 2.0, App.Vector(300.0, y, 3.0), App.Vector(0, 0, 1))
    shroud_shape = shroud_shape.cut(cone)
shroud_shape = shroud_shape.removeSplitter()
shroud = feature('PSU_Air_Shroud', 'PSU Air Shroud - Dual Fan to Dual EPP-500', shroud_shape, printed, (0.95, 0.55, 0.15))
shroud.addProperty('App::PropertyString', 'Airflow', 'Design')
shroud.Airflow = '+X; two 40 mm fans to both Mean Well EPP-500-48 supplies'
shroud.addProperty('App::PropertyString', 'PrintOrientation', 'Design')
shroud.PrintOrientation = 'Roof on build plate with duct opening upward; 279 mm length requires a 300 mm class bed'
shroud.addProperty('App::PropertyLength', 'NominalWall', 'Design')
shroud.NominalWall = 3.0
shroud.addProperty('App::PropertyLength', 'InletGasketAllowance', 'Design')
shroud.InletGasketAllowance = 0.178438

spacer_thickness = 4.822
for index, (yc, zc) in enumerate(fan_centers, 1):
    spacer = box(0.0, yc - 21.25, zc - 21.25, spacer_thickness, 42.5, 42.5)
    spacer = spacer.cut(cyl_x(-0.5, yc, zc, 19.0, spacer_thickness + 1.0))
    for my, mz in fan_mounts:
        if abs(my - yc) < 20 and abs(mz - zc) < 20:
            spacer = spacer.cut(cyl_x(-0.5, my, mz, 1.75, spacer_thickness + 1.0))
    cable_y = 39.67 if index == 1 else 99.67
    spacer = spacer.cut(cyl_x(-0.5, cable_y, 41.5, 2.5, spacer_thickness + 1.0))
    feature('Fan_Spacer_%d' % index, 'Rigid Fan Sealing Spacer %d - 4.822 mm' % index, spacer, printed, (0.95, 0.55, 0.15))

board_mounts = [(64.0, 10.0), (64.0, 36.0), (60.0, 16.0), (60.0, 30.0)]
bracket_mounts = [(y, z) for y in [55.0, 63.0] for z in [4.3, 42.5]]
board_shape = box(6.0, 51.0, 2.0, 1.6, 16.0, 42.0)
for y, z in board_mounts:
    board_shape = board_shape.cut(cyl_x(5.5, y, z, 1.1, 3.0))
indicator_board = feature('Indicator_PCB', 'Front Panel Indicator PCB - 16 x 42 mm', board_shape, electronics, (0.05, 0.45, 0.12))
indicator_board.addProperty('App::PropertyString', 'KiCadProject', 'Design')
indicator_board.KiCadProject = 'Hardware/FrontPanelIndicator/FrontPanelIndicator.kicad_pcb'

frame = box(12.0, 51.0, 2.0, 3.0, 16.0, 42.0)
frame = frame.cut(box(11.5, 55.0, 8.0, 4.0, 8.0, 30.0))
for z in [16.0, 30.0]:
    frame = frame.fuse(box(12.0, 55.0, z - 2.0, 3.0, 8.0, 4.0))
for y, z in board_mounts:
    standoff = cyl_x(7.6, y, z, 3.5, 7.4)
    standoff = standoff.cut(cyl_x(7.0, y, z, 1.6, 8.5))
    frame = frame.fuse(standoff)
for y, z in bracket_mounts:
    boss = cyl_x(0.0, y, z, 3.2, 6.0)
    boss = boss.cut(cyl_x(-0.5, y, z, 2.0, 6.2))
    boss = boss.cut(cyl_x(5.7, y, z, 1.6, 0.8))
    frame = frame.fuse(boss)
frame = frame.fuse(box(5.9, 51.0, 1.0, 6.2, 16.0, 1.0))
frame = frame.fuse(box(5.9, 51.0, 44.0, 6.2, 16.0, 1.0))
frame = frame.removeSplitter()
bracket = feature('LED_PCB_Bracket', 'LED PCB Bracket - Independent Four-Point Panel Mount', frame, printed, (0.95, 0.55, 0.15))
bracket.addProperty('App::PropertyString', 'PCBMount', 'Design')
bracket.PCBMount = 'Four M2 x 6 PCB screws and M2 inserts; four independent M3 x 6 front-panel screws stopping before the PCB'

led_colors = [(0.1, 0.9, 0.2), (0.1, 0.9, 0.2), (0.95, 0.8, 0.1), (0.1, 0.9, 0.2), (0.95, 0.15, 0.1)]
led_mpns = ['WP7104SGC', 'WP7104SGC', 'WP7104SYD', 'WP7104SGC', 'WP7104SRD']
for i, z in enumerate([9.0, 16.0, 23.0, 30.0, 37.0]):
    led = cyl_x(0.0, 54.0, z, 1.5, 6.0)
    led_obj = feature('Status_LED_%d' % (i + 1), 'Kingbright %s 3 mm Status LED' % led_mpns[i], led, electronics, led_colors[i])
    led_obj.addProperty('App::PropertyString', 'ManufacturerPart', 'BOM')
    led_obj.ManufacturerPart = 'Kingbright ' + led_mpns[i]
    led_obj.addProperty('App::PropertyString', 'Distributor', 'BOM')
    led_obj.Distributor = 'Mouser 604-' + led_mpns[i]

for i, (y, z) in enumerate(fan_mounts):
    screw = cyl_x(-1.0, y, z, 1.5, 45.0).fuse(cyl_x(-5.0, y, z, 2.75, 3.0))
    feature('Fan_M3x45_Screw_%02d' % (i + 1), 'M3 x 45 Fan/Shroud Screw %02d' % (i + 1), screw, hardware, (0.65, 0.67, 0.7))
    front_washer = cyl_x(-2.0, y, z, 4.5, 1.0).cut(cyl_x(-2.5, y, z, 1.6, 2.0))
    rear_washer = cyl_x(36.0, y, z, 4.5, 1.0).cut(cyl_x(35.5, y, z, 1.6, 2.0))
    feature('Fan_Front_Washer_%02d' % (i + 1), 'M3 Front Washer %02d' % (i + 1), front_washer, hardware, (0.7, 0.7, 0.72))
    feature('Fan_Rear_Washer_%02d' % (i + 1), 'M3 Rear Washer %02d' % (i + 1), rear_washer, hardware, (0.7, 0.7, 0.72))
    nut = hex_x(37.0, y, z, 5.5, 4.0, 1.5)
    feature('Fan_M3_Nut_%02d' % (i + 1), 'M3 Nylon-Insert Locknut %02d' % (i + 1), nut, hardware, (0.65, 0.67, 0.7))

for i, (y, z) in enumerate(bracket_mounts, 1):
    screw = cyl_x(-1.0, y, z, 1.5, 6.0).fuse(cyl_x(-2.5, y, z, 2.75, 1.5))
    feature('Bracket_M3x6_Screw_%d' % i, 'M3 x 6 Button Head Indicator Bracket Screw %d' % i, screw, hardware, (0.65, 0.67, 0.7))
    insert = cyl_x(0.0, y, z, 2.0, 5.7).cut(cyl_x(-0.5, y, z, 1.5, 6.7))
    feature('Bracket_M3_Insert_%d' % i, 'M3 Heat-Set Indicator Bracket Insert %d' % i, insert, hardware, (0.8, 0.65, 0.2))
for i, (y, z) in enumerate(board_mounts, 1):
    screw = cyl_x(6.0, y, z, 1.0, 6.0).fuse(cyl_x(4.8, y, z, 2.0, 1.2))
    feature('Indicator_M2x6_Screw_%d' % i, 'M2 x 6 Indicator PCB Screw %d' % i, screw, hardware, (0.65, 0.67, 0.7))
    insert = cyl_x(7.6, y, z, 1.6, 4.0).cut(cyl_x(7.0, y, z, 1.0, 5.0))
    feature('Indicator_M2_Insert_%d' % i, 'M2 Heat-Set Indicator PCB Insert %d' % i, insert, hardware, (0.8, 0.65, 0.2))

for i, y in enumerate([12.0, 106.0]):
    screw = cyl_z(300.0, y, -7.0, 2.0, 10.0)
    head = Part.makeCone(2.0, 4.0, 2.0, App.Vector(300.0, y, 3.0), App.Vector(0, 0, 1))
    screw = screw.fuse(head)
    feature('Shroud_M4_Countersunk_%d' % (i + 1), 'M4 x 12 Flat Head Shroud Screw %d' % (i + 1), screw, hardware, (0.65, 0.67, 0.7))
    feature('Shroud_M4_Nut_%d' % (i + 1), 'M4 Nut %d' % (i + 1), hex_z(300.0, y, -3.2, 7.0, 3.2, 2.0), hardware, (0.65, 0.67, 0.7))
    washer = cyl_z(300.0, y, -4.2, 6.0, 1.0).cut(cyl_z(300.0, y, -4.7, 2.15, 2.0))
    feature('Shroud_M4_Washer_%d' % (i + 1), 'M4 Oversized Rear Washer %d' % (i + 1), washer, hardware, (0.7, 0.7, 0.72))

for i, y in enumerate([-7.5, 125.5]):
    z = 22.5
    screw = cyl_x(-2.0, y, z, 2.0, 22.0)
    screw = screw.fuse(cyl_x(-10.0, y, z, 4.0, 8.0))
    thumb = feature('Captive_M4_Thumbscrew_%d' % (i + 1), 'McMaster 95536A357 Captive M4 Thumbscrew %d' % (i + 1), screw, hardware, (0.35, 0.38, 0.42))
    thumb.addProperty('App::PropertyString', 'Retention', 'Design')
    thumb.Retention = 'Two 12 mm washers bridge the 9 mm hole; 91065A850 retainer behind panel; receiver front at X=14.5 mm'
    front_washer = cyl_x(-2.0, y, z, 6.0, 1.0).cut(cyl_x(-2.5, y, z, 2.15, 2.0))
    rear_washer = cyl_x(0.0, y, z, 6.0, 1.0).cut(cyl_x(-0.5, y, z, 2.15, 2.0))
    feature('Thumbscrew_Front_Washer_%d' % (i + 1), 'M4 12 mm Front Washer %d' % (i + 1), front_washer, hardware, (0.7, 0.7, 0.72))
    feature('Thumbscrew_Rear_Washer_%d' % (i + 1), 'M4 12 mm Rear Washer %d' % (i + 1), rear_washer, hardware, (0.7, 0.7, 0.72))
    clip = cyl_x(1.0, y, z, 4.0, 0.32).cut(cyl_x(0.5, y, z, 1.9, 1.0))
    feature('Thumbscrew_Retainer_%d' % (i + 1), 'McMaster 91065A850 M4 Retainer %d' % (i + 1), clip, hardware, (0.7, 0.7, 0.72))

for i, (x, y) in enumerate(psu_mounts, 1):
    shaft = cyl_z(x, y, 0.6, 1.5, 12.3)
    head = Part.makeCone(3.0, 1.5, 1.5, App.Vector(x, y, -1.1), App.Vector(0, 0, 1))
    head = head.fuse(cyl_z(x, y, 0.4, 1.5, 0.2))
    feature('PSU_M3x14_Flat_Screw_%02d' % i, 'M3 x 14 Flat Head PSU Screw %02d' % i, shaft.fuse(head), hardware, (0.65, 0.67, 0.7))
    washer = cyl_z(x, y, 7.6, 4.5, 1.0).cut(cyl_z(x, y, 7.1, 1.6, 2.0))
    feature('PSU_M3_Washer_%02d' % i, 'M3 PSU PCB Washer %02d' % i, washer, hardware, (0.7, 0.7, 0.72))
    feature('PSU_M3_Nut_%02d' % i, 'M3 PSU PCB Nut %02d' % i, hex_z(x, y, 8.6, 5.5, 2.4, 1.5), hardware, (0.65, 0.67, 0.7))

for i, (x, y, radius) in enumerate(mount_positions):
    if x == 300.0:
        continue
    standoff = hex_z(x, y, 1.0, 5.5, 12.0, 1.5)
    feature('DCDC_M3_Standoff_%d' % (i + 1), 'M3 x 12 Standoff %d' % (i + 1), standoff, downstream, (0.8, 0.65, 0.2))
    screw = cyl_z(x, y, 1.0, 1.5, 14.0).fuse(cyl_z(x, y, 14.6, 2.75, 1.5))
    feature('DCDC_M3_Mount_Screw_%d' % (i + 1), 'M3 x 14 DCDC Mount Screw %d' % (i + 1), screw, hardware, (0.65, 0.67, 0.7))

board_envelope = chamfered_plate(312.0, 4.0, 13.0, 133.0, 110.0, 1.6, 2.5)
board_obj = feature('DCDC_Max_PCB_Envelope', 'Future DCDC PCB - Downstream Maximum 133 x 110 mm', board_envelope, downstream, (0.05, 0.35, 0.12), 35)
board_obj.addProperty('App::PropertyString', 'OutlineMapping', 'Design')
board_obj.OutlineMapping = 'KiCad (0,0) maps to tray (312,4); board bottom Z=13; 1.6 mm thickness'
heatsink_keepout = box(317.0, 9.0, 14.6, 123.0, 100.0, 25.0)
for x, y in [(320.0, 12.0), (320.0, 106.0), (440.0, 12.0), (440.0, 106.0)]:
    heatsink_keepout = heatsink_keepout.cut(cyl_z(x, y, 14.0, 6.0, 26.0))
keepout = feature('DCDC_Heatsink_Keepout', 'Reserved Downstream Heatsink/Cable Space Above PCB - 25 mm', heatsink_keepout, downstream, (0.2, 0.5, 0.9), 85)
keepout.addProperty('App::PropertyString', 'Purpose', 'Design')
keepout.Purpose = 'Reserved volume only; no DCDC components are designed in this pass'

part_numbers = {
    'Fan_M3x45_Screw': '91292A025',
    'Fan_Front_Washer': '91116A120',
    'Fan_Rear_Washer': '91116A120',
    'Fan_M3_Nut': '90576A811',
    'Shroud_M4_Countersunk': '92125A192',
    'Shroud_M4_Nut': '91828A231',
    'Shroud_M4_Washer': '91116A130',
    'Captive_M4_Thumbscrew': '95536A357',
    'Thumbscrew_Front_Washer': '91116A130',
    'Thumbscrew_Rear_Washer': '91116A130',
    'Thumbscrew_Retainer': '91065A850',
    'Bracket_M3x6_Screw': '92095A179',
    'Bracket_M3_Insert': '94459A140',
    'Indicator_M2x6_Screw': '91200A102',
    'Indicator_M2_Insert': '94459A722',
    'PSU_M3x14_Flat_Screw': '92125A133',
    'PSU_M3_Washer': '91116A120',
    'PSU_M3_Nut': '91828A211',
    'DCDC_M3_Mount_Screw': '92095A168',
}
for obj in hardware.Group:
    for prefix, part_number in part_numbers.items():
        if obj.Name.startswith(prefix):
            obj.addProperty('App::PropertyString', 'ManufacturerPart', 'BOM')
            obj.ManufacturerPart = 'McMaster-Carr ' + part_number
            break
for obj in downstream.Group:
    if obj.Name.startswith('DCDC_M3_Standoff'):
        obj.addProperty('App::PropertyString', 'ManufacturerPart', 'BOM')
        obj.ManufacturerPart = 'McMaster-Carr 95947A039'
for name, part_number in [('Part__Feature080', 'Same Sky CFM-4028BH-1350-689-22'), ('Part__Feature081', 'Same Sky CFM-4028BH-1350-689-22'), ('EPP_500_48', 'Mean Well EPP-500-48'), ('EPP_500_001', 'Mean Well EPP-500-48')]:
    obj = doc.getObject(name)
    if not hasattr(obj, 'ManufacturerPart'):
        obj.addProperty('App::PropertyString', 'ManufacturerPart', 'BOM')
    obj.ManufacturerPart = part_number

for obj in doc.Objects:
    if obj.TypeId in ['App::Line', 'App::Plane', 'App::Point']:
        obj.Visibility = False
    if obj.TypeId == 'Part::Feature':
        obj.Visibility = True
for obj in [printed, hardware, downstream, electronics]:
    obj.Visibility = True
for obj in doc.Objects:
    if obj.Name.startswith('DCDC_Heatsink_Keepout'):
        obj.Visibility = False

doc.recompute()
for name, filename in [('PSU_Air_Shroud', 'PSU_Air_Shroud.stl'), ('LED_PCB_Bracket', 'LED_PCB_Bracket.stl'), ('Fan_Spacer_1', 'Fan_Spacer.stl')]:
    obj = doc.getObject(name)
    if not obj.Shape.isValid() or len(obj.Shape.Solids) != 1:
        raise RuntimeError('%s is not one valid printable solid' % name)
    Mesh.export([obj], os.path.join(OUT_DIR, filename))

if App.GuiUp and 'Unnamed' in App.listDocuments():
    original = App.getDocument('Unnamed')
    for i in range(40):
        original_name = 'Part__Feature%03d' % i if i else 'Part__Feature'
        source = original.getObject(original_name)
        if not source:
            continue
        for target_name in [original_name, 'Part__Feature%03d' % (i + 40)]:
            target = doc.getObject(target_name)
            if target and target.ViewObject:
                target.ViewObject.ShapeColor = source.ViewObject.ShapeColor
                target.ViewObject.DiffuseColor = source.ViewObject.DiffuseColor
                target.ViewObject.Transparency = source.ViewObject.Transparency
                target.Visibility = True
if shroud.ViewObject:
    shroud.ViewObject.Transparency = 65

doc.save()
print('Saved', DOC_PATH)
print('Fan mounting holes', len(fan_mounts), 'hex openings', len(hex_centers))
for name in ['PSU_Air_Shroud', 'LED_PCB_Bracket', 'DCDC_Max_PCB_Envelope']:
    obj = doc.getObject(name)
    print(name, 'valid', obj.Shape.isValid(), 'solids', len(obj.Shape.Solids), 'BB', obj.Shape.BoundBox, 'volume', obj.Shape.Volume)
print('Tray valid', body.Shape.isValid(), 'solids', len(body.Shape.Solids), 'PSU mounts', len(psu_mounts))
App.closeDocument(doc.Name)
