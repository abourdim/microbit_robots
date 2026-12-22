import json,sys
R0805='Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder'; C0805='Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder'
def R(v,l,a,b_): return dict(fp=R0805,value=v,LCSC=l,pins={'1':a,'2':b_})
def C(v,l,a,b_): return dict(fp=C0805,value=v,LCSC=l,pins={'1':a,'2':b_})
P={}
P['remove']="C8 C10 BT1 J2 J3 U2 U3 L1 Q4 Q5 SW1 R45 R46 R47 R48 R49 C2 R10 R13 R18 R19 C6 C71 C72 C73 C74 C75 G2".split()
P['holder_box']=[101,51.5,163,109.5]
P['repin']={'J1':{'2':'GND'},'Q2':{'3':'/BAT_F','2':'/BAT_REV'},'R14':{'2':'GND'}}
P['revalue']={'R15':['150k','C286598'],'J1':['4xAA in (JST-PH)','C173752']}
P['new']={
 'BT1':dict(fp='4wd_camera_robot:BatteryHolder_4xAA_BH-AA-B5BJ008_TopZipTie',value='4xAA holder BH-AA-B5BJ008',LCSC='C5290187',pins={}),
 'F1':dict(fp='Fuse:Fuse_1206_3216Metric_Pad1.42x1.75mm_HandSolder',value='4A fast',LCSC='C206971',pins={'1':'/BAT_RAW','2':'/BAT_F'}),
 'Q4':dict(fp='Package_TO_SOT_SMD:SOT-23_Handsoldering',value='AO3401A',LCSC='C347476',pins={'1':'/PWR_G','2':'/BAT_REV','3':'/BAT+'}),
 'R10':R('10k','C2930231','/BAT_REV','/PWR_G'),
 'SW1':dict(fp='4wd_camera_robot:SK12D07VG4',value='POWER slide',LCSC='C393937',pins={'COM':'/PWR_G','1':'GND','M1':'GND','M2':'GND'}),
 'U2':dict(fp='Package_TO_SOT_SMD:SOT-23-6_Handsoldering',value='TPS565208',LCSC='C2650336',pins={'1':'GND','2':'/BUCK_SW','3':'/BAT+','4':'/BUCK_FB','5':'/BUCK_EN','6':'/BUCK_BST'}),
 'L1':dict(fp='Inductor_SMD:L_Bourns_SRP7028A_7.3x6.6mm',value='4.7µH SRP7028A',LCSC='C840529',pins={'1':'/BUCK_SW','2':'VSYS'}),
 'C2':C('22µF 25V','C45783','/BAT+','GND'),'C6':C('22µF 25V','C45783','/BAT+','GND'),
 'C71':C('22µF 10V','C29277','VSYS','GND'),'C72':C('22µF 10V','C29277','VSYS','GND'),
 'C73':C('100nF','C314285','/BUCK_BST','/BUCK_SW'),
 'R13':R('51k','C325782','VSYS','/BUCK_FB'),'R18':R('9.1k','C325830','/BUCK_FB','GND'),
 'R19':R('100k','C149504','/BAT+','/BUCK_EN'),
}
L=json.load(open(sys.argv[1])); P.update(L)
json.dump(P,open(sys.argv[2],'w'),indent=0)
