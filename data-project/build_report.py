"""Build Power BI project source with an embedded snapshot and no absolute paths."""
import base64, json, zlib
from pathlib import Path

root = Path('powerbi')
def save(path, obj):
    target = root/path
    target.parent.mkdir(exist_ok=True, parents=True)
    target.write_text(json.dumps(obj, indent=2),encoding='utf8')

save('Retail.pbip',dict(version='1.0',artifacts=[{'report':{'path':'Retail.Report'}}],settings={'enableAutoRecovery':True}))
save('Retail.Report/definition.pbir',dict(version='4.0',datasetReference={'byPath':{'path':'../Retail.SemanticModel'}}))
save('Retail.SemanticModel/definition.pbism',dict(version='1.0',settings={}))
data = Path('data/orders.csv').read_bytes()
packed = zlib.compress(data)[2:-4]
assert zlib.decompress(packed,-15)==data
payload = base64.b64encode(packed).decode()
fields = data.decode().splitlines()[0].split(',')
columns, types = [], []
for field in fields:
    string = field in ['Date','City','Category']
    columns.append(dict(name=field,sourceColumn=field,dataType='string' if string else 'int64',summarizeBy='none'))
    types.append('{"'+field+'", '+('type text' if string else 'Int64.Type')+'}')
m = ['let','  Raw = Binary.Decompress(Binary.FromText("'+payload+'", BinaryEncoding.Base64), Compression.Deflate),',
     '  Headers = Table.PromoteHeaders(Csv.Document(Raw,[Delimiter=",", Encoding=65001])),',
     '  Typed = Table.TransformColumnTypes(Headers, {'+', '.join(types)+'})','in Typed']
dax = {'Order Count':'COUNTROWS(Orders)','Net Sales':'SUM(Orders[Revenue])',
       'Total Contribution':'SUM(Orders[Contribution])','Return Rate':'DIVIDE(SUM(Orders[Returned]), [Order Count])',
       'Per Order':'DIVIDE([Total Contribution],[Order Count])',
       'Contribution Margin':'DIVIDE([Total Contribution],[Net Sales])'}
measures = [dict(name=k,expression=v,formatString='0.00%' if k in ['Return Rate','Contribution Margin'] else '#,0.00' if k=='Per Order' else '#,0') for k,v in dax.items()]
table = dict(name='Orders',columns=columns, measures=measures,partitions=[dict(name='Orders',mode='import',source=dict(type='m',expression=m))])
save('Retail.SemanticModel/model.bim',dict(name='Retail',compatibilityLevel=1550,model=dict(culture='en-US',defaultPowerBIDataSourceVersion='powerBI_V3',tables=[table])))
visuals = []
def visual(kind,x,y,w,h,roles):
    i=len(visuals)
    pos=dict(x=x,y=y,width=w,height=h,z=i,tabOrder=i)
    query={'Version':2,'From':[{'Name':'o','Entity':'Orders','Type':0}],'Select':[]}
    projections={}
    for role,field in roles.items():
        key='Orders.'+field
        expression={'Expression':{'SourceRef':{'Source':'o'}},'Property':field}
        query['Select'].append({'Measure' if field in dax else 'Column':expression,'Name':key,'NativeReferenceName':field})
        projections[role]=[{'queryRef':key}]
    single=dict(visualType=kind,projections=projections,prototypeQuery=query,drillFilterOtherVisuals=True)
    config=dict(name=f'{i+1:020x}',layouts=[dict(id=0,position=pos)],singleVisual=single)
    visuals.append(dict(**pos,config=json.dumps(config),filters='[]'))
for i,k in enumerate(list(dax)[:4]):
    visual('card',10+315*i,10,305,140,{'Values':k})
visual('clusteredBarChart',10,170,620,320,{'Category':'Category','Y':'Total Contribution'})
visual('clusteredColumnChart',650,170,610,320,{'Category':'Discount','Y':'Per Order'})
visual('clusteredBarChart',10,500,620,210,{'Category':'Category','Y':'Return Rate'})
visual('slicer',650,500,300,210,{'Values':'City'})
visual('slicer',960,500,300,210,{'Values':'Category'})
page=dict(name='ReportSectionRetail',displayName='Returns and discounts | INR',ordinal=0,width=1280,height=720,displayOption=1,filters='[]',config='{}',visualContainers=visuals)
save('Retail.Report/report.json',dict(config=json.dumps({'version':'5.55','activeSectionIndex':0}),sections=[page],filters='[]',resourcePackages=[],layoutOptimization=0))
root.joinpath('measures.dax').write_text('\n\n'.join(k+' = '+v for k,v in dax.items()))
