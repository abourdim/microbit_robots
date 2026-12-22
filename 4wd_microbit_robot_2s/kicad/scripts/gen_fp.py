"""Build the project footprint library 4wd_camera_robot.pretty:
copies of footprints reused from earlier boards + generated hand-solder variants."""
import os, shutil, re
from sexp import parse, dump, find, findall, Sym

PRJ = r'D:/work/dev/16_workshop/1000_share/01_new_design/kicad'
OUT = PRJ + '/kicad_parts/footprints/4wd_camera_robot.pretty'
K = r'C:/Program Files/KiCad/9.0/share/kicad/footprints'
V52 = r'D:/work/dev/16_workshop/01_kicad/2_esp32_cam_plugin/v5.2/kicad_parts/footprints'
V8 = r'D:/work/dev/16_workshop/01_kicad/2_esp32_cam_plugin/v8/kicad_parts/footprints'

COPY = [
    (V52, 'esp32_cam', 'ESP32-CAM'),
    (V52, 'claude_micro_switch', 'SW_ROCPU_DS037-01C_THT_Horizontal'),
    (V52, '02_SK12D07VG4', 'SK12D07VG4'),
    (V52, 'Package_SO', 'SOIC-16_3.9x9.9mm_P1.27mm_HandSolder'),
    (V52, 'Button_Switch_SMD', 'SW_SPST_Omron_B3FS-100xP_HandSolder'),
    (V8, 'BAT18650', 'BatteryHolder_18650_1x_THT'),
    (V8, 'robot_mech', 'N20_Bracket_Motor_Wheel43'),
    (V8, 'haksys', 'led_tx1812cxa_5050_hand_soldering'),
    (V8, 'Connector_PinSocket_2.54mm', 'GY-521_MPU6050_PinSocket_1x08_Vertical'),
    (V8, 'Inductor_SMD', 'L_Changjiang_FXL0630'),
    (V8, 'robot_handsolder', 'so-8_HandSolder'),
    (V8, 'robot_handsolder', 'ESOP-8_EP_HandSolder'),
    (V8, 'robot_handsolder', 'D_SOD-123_HandSolder'),
    (V8, 'robot_handsolder', 'CP_Elec_6.3x7.7_HandSolder'),
    (V52, 'Connector_USB', 'USB_C_Receptacle_HRO_TYPE-C-31-M-17_HandSolder'),
    (V8, 'TerminalBlock_Phoenix', 'TerminalBlock_Phoenix_MPT-0,5-2-2.54_1x02_P2.54mm_Horizontal'),
]

# (source lib, name, extension mm, pads to leave alone)
HS = [
    ('Package_SO', 'TSSOP-16_4.4x5mm_P0.65mm', 0.9, set()),
    ('Package_SO', 'TSSOP-24_4.4x7.8mm_P0.65mm', 0.9, set()),
    ('Package_SO', 'TSSOP-28_4.4x9.7mm_P0.65mm', 0.9, set()),
    ('Package_SON', 'Texas_DRC0010J_ThermalVias', 0.8, {'11', ''}),
    ('Connector_USB', 'USB_C_Receptacle_HRO_TYPE-C-31-M-12', 0.7, set()),
    ('Connector_JST', 'JST_SH_BM04B-SRSS-TB_1x04-1MP_P1.00mm_Vertical', 0.8, set()),
]


def handsolder(src, dst, name, ext, skip):
    t = parse(open(src, encoding='utf-8').read())
    t[1] = name
    n = 0
    for p in findall(t, 'pad'):
        if str(p[2]) != 'smd' or str(p[1]) in skip:
            continue
        at = find(p, 'at'); size = find(p, 'size')
        x, y = float(at[1]), float(at[2])
        rot = float(at[3]) if len(at) > 3 else 0.0
        w, h = float(size[1]), float(size[2])
        if rot % 180 == 90:
            w, h = h, w            # board-axis size
        if w >= h:                 # long axis = X
            if abs(x) < 0.05:
                continue
            s = 1 if x > 0 else -1
            x += s * ext / 2; w += ext
        else:
            if abs(y) < 0.05:
                continue
            s = 1 if y > 0 else -1
            y += s * ext / 2; h += ext
        if rot % 180 == 90:
            w, h = h, w
        at[1], at[2] = x, y
        size[1], size[2] = w, h
        n += 1
    # vias in thermal pads: 0.3 mm drill (board minimum), 0.6 mm pad; bigger holes also help soldering from the back
    for p in findall(t, 'pad'):
        dr = find(p, 'drill')
        if str(p[2]) == 'thru_hole' and dr and str(dr[1]) != 'oval' and float(dr[1]) < 0.3:
            dr[1] = 0.3
            size = find(p, 'size'); size[1], size[2] = 0.6, 0.6
    # grow courtyard rectangles/lines by ext on every side (simple bbox scale)
    for g in findall(t, 'fp_line') + findall(t, 'fp_rect'):
        lay = find(g, 'layer')
        if lay and 'CrtYd' in str(lay[1]):
            for k in ('start', 'end'):
                e = find(g, k)
                e[1] = float(e[1]) + (ext if float(e[1]) > 0 else -ext)
                e[2] = float(e[2]) + (ext if float(e[2]) > 0 else -ext)
    # 3D model: the KiCad library has no step for this HRO connector; use the project copy
    if name.startswith('USB_C_Receptacle_HRO_TYPE-C-31-M-12'):
        m = find(t, 'model')
        m[1] = '${KIPRJMOD}/kicad_parts/3dmodels/Connector_USB.3dshapes/HRO_TYPE-C-31-M-12.step'
        find(find(m, 'offset'), 'xyz')[1:4] = [-4.5, -3.65, 0]
        find(find(m, 'rotate'), 'xyz')[1:4] = [-90, 0, 0]
    d = find(t, 'descr')
    if d:
        d[1] = d[1] + ' | hand-solder variant: signal pads %.1f mm longer outward, vias 0.3 mm drill' % ext
    open(dst, 'w', encoding='utf-8').write(dump(t) + '\n')
    return n


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for base, lib, name in COPY:
        shutil.copy(f'{base}/{lib}.pretty/{name}.kicad_mod', f'{OUT}/{name}.kicad_mod')
    # N20 bracket: 2 x M2 screw holes, 18 mm apart across the motor (as in the bracket model),
    # with a courtyard circle the size of the screw head so DRC sees parts that sit on it
    f = f'{OUT}/N20_Bracket_Motor_Wheel43.kicad_mod'
    t = parse(open(f, encoding='utf-8').read())
    for y in (-9, 9):
        t.append(parse('(pad "" np_thru_hole circle (at 0 %s) (size 2.2 2.2) (drill 2.2) (layers "*.Cu" "*.Mask"))' % y))
        for lay in ('F.CrtYd', 'B.CrtYd'):
            t.append(parse('(fp_circle (center 0 %s) (end 2.1 %s) (stroke (width 0.05) (type solid)) (fill no) (layer "%s"))' % (y, y, lay)))
    d = find(t, 'descr')
    if d:
        d[1] = str(d[1]) + ' | 2 x M2 bracket holes at (0, +-9)'
    open(f, 'w', encoding='utf-8').write(dump(t) + chr(10))
    # ESP32-CAM: module raised on its 2 x 8 female headers (8.5 mm), sockets shown too
    f = f'{OUT}/ESP32-CAM.kicad_mod'
    t = parse(open(f, encoding='utf-8').read())
    m = find(t, 'model')
    find(find(m, 'offset'), 'xyz')[3] = 8.5
    # module outline on F.Fab: on the silkscreen it would cross the small parts placed under the module
    for g in findall(t, 'fp_line') + findall(t, 'fp_rect') + findall(t, 'fp_poly') + findall(t, 'fp_circle') + findall(t, 'fp_arc'):
        lay = find(g, 'layer')
        if lay and str(lay[1]) == 'F.SilkS':
            lay[1] = 'F.Fab'
    for x in (0, 22.86):
        t.append(parse('(model "${KIPRJMOD}/kicad_parts/3dmodels/Connector_PinSocket_2.54mm.3dshapes/PinSocket_1x08_P2.54mm_Vertical.step"'
                       ' (offset (xyz %s 17.78 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))' % x))
    open(f, 'w', encoding='utf-8').write(dump(t) + chr(10))
    for lib, name, ext, skip in HS:
        n = handsolder(f'{K}/{lib}.pretty/{name}.kicad_mod', f'{OUT}/{name}_HandSolder.kicad_mod',
                       name + '_HandSolder', ext, skip)
        print('hand-solder', name, n, 'pads')
    # 3D models used by the copied footprints
    src3d = r'D:/work/dev/16_workshop/01_kicad/2_esp32_cam_plugin/v8/kicad_parts/3dmodels'
    if os.path.isdir(src3d) and not os.path.isdir(PRJ + '/kicad_parts/3dmodels'):
        shutil.copytree(src3d, PRJ + '/kicad_parts/3dmodels')
    # silkscreen off the pads (the longer hand-solder pads reach some outlines and pin-1 marks)
    from silkclip import clip_file
    for f in sorted(os.listdir(OUT)):
        n = clip_file(f'{OUT}/{f}')
        if n:
            print('silk clipped', f, n)
    print(sorted(os.listdir(OUT)))
