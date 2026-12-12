#!/usr/bin/env python3
"""Synchronize document Info and XMP from presentation front matter.

Optional maintenance tool: install requirements-maintenance.txt first.
Does not alter slides or infer unknown event days/creation dates.
"""
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import argparse
import json
import xml.etree.ElementTree as ET

import pikepdf
from content import load_content, public_file

ROOT = Path(__file__).resolve().parent.parent
NS = {'x':'adobe:ns:meta/', 'rdf':'http://www.w3.org/1999/02/22-rdf-syntax-ns#',
      'dc':'http://purl.org/dc/elements/1.1/', 'pdf':'http://ns.adobe.com/pdf/1.3/',
      'xmp':'http://ns.adobe.com/xap/1.0/', 'presentation':'https://afzouni.ir/ns/presentation/1.0/'}
for prefix, uri in NS.items():
    ET.register_namespace(prefix, uri)


def tag(prefix, name):
    return '{'+NS[prefix]+'}'+name


def year_of(item):
    if item.get('year'):
        return item['year']
    from build import jalali
    return int(jalali(item['date']).split()[-1].translate(str.maketrans('۰۱۲۳۴۵۶۷۸۹', '0123456789')))


def page_content(pdf):
    result = []
    for page in pdf.pages:
        contents = page.obj.get('/Contents')
        streams = list(contents) if isinstance(contents, pikepdf.Array) else [contents] if contents is not None else []
        result.append((tuple(page.mediabox), tuple(sha256(stream.read_bytes()).hexdigest() for stream in streams)))
    return result


def xmp_packet(item, author, year, source_url, modified, creator):
    root = ET.Element(tag('x', 'xmpmeta'))
    rdf = ET.SubElement(root, tag('rdf', 'RDF'))
    desc = ET.SubElement(rdf, tag('rdf', 'Description'), {tag('rdf', 'about'):''})
    def value(prefix, key, text):
        ET.SubElement(desc, tag(prefix,key)).text = text
    def sequence(key, values, kind='Seq'):
        container = ET.SubElement(ET.SubElement(desc,tag('dc',key)),tag('rdf',kind))
        for text in values:
            ET.SubElement(container,tag('rdf','li')).text=text
    def alternative(key, text):
        alt = ET.SubElement(ET.SubElement(desc,tag('dc',key)),tag('rdf','Alt'))
        ET.SubElement(alt,tag('rdf','li'),{'{http://www.w3.org/XML/1998/namespace}lang':'x-default'}).text=text
        ET.SubElement(alt,tag('rdf','li'),{'{http://www.w3.org/XML/1998/namespace}lang':'fa'}).text=text
    alternative('title', item['title'])
    alternative('description', item['description']+' | '+item['source']+' | سال '+str(year)+' شمسی')
    sequence('creator',[author])
    sequence('language',['fa-IR'], 'Bag')
    sequence('subject',[item['title'],item['source'],str(year)+' شمسی'], 'Bag')
    value('dc','format','application/pdf')
    value('dc','source',source_url)
    value('presentation','year',str(year))
    value('presentation','calendar','Solar Hijri')
    value('presentation','venue',item['source'])
    if item.get('date'):
        value('presentation','eventDate',item['date'])
    value('pdf','Producer','pikepdf '+pikepdf.__version__)
    value('pdf','Keywords',', '.join([item['title'],item['source'],str(year)+' شمسی']))
    value('xmp','ModifyDate',modified)
    value('xmp','MetadataDate',modified)
    if creator:
        value('xmp','CreatorTool',creator)
    return ET.tostring(root,encoding='utf-8',xml_declaration=True)


def update_all(root=ROOT):
    data = load_content(root)
    modified = datetime.now(timezone.utc).replace(microsecond=0)
    audit=[]
    for item in data['presentations']:
        if not item.get('pdf'):
            continue
        path = public_file(root,item['pdf'])
        year = year_of(item)
        source_url = data['siteUrl'].rstrip('/')+'/presentations/'+item['slug']+'/'
        target = path.with_suffix('.metadata-tmp.pdf')
        try:
            with pikepdf.open(path) as pdf:
                original_pages = page_content(pdf)
                creator = str(pdf.docinfo.get('/Creator',''))
                # Replace all old document-level metadata instead of leaving stale XMP fields.
                for key in list(pdf.docinfo.keys()):
                    del pdf.docinfo[key]
                metadata = {'/Title':item['title'],'/Author':data['name'],
                            '/Subject':item['description']+' | '+item['source']+' | سال '+str(year)+' شمسی',
                            '/Keywords':', '.join([item['title'],item['source'],str(year)+' شمسی']),
                            '/PresentationYear':str(year),'/Calendar':'Solar Hijri', '/URL':source_url,
                            '/Producer':'pikepdf '+pikepdf.__version__,
                            '/ModDate':modified.strftime("D:%Y%m%d%H%M%S+00'00'")}
                if creator:
                    metadata['/Creator']=creator
                if item.get('date'):
                    metadata['/PresentationDate']=item['date']
                for key,value in metadata.items():
                    pdf.docinfo[key]=value
                stream = pdf.make_stream(xmp_packet(item,data['name'],year,source_url,modified.isoformat(),creator))
                stream.Type=pikepdf.Name('/Metadata')
                stream.Subtype=pikepdf.Name('/XML')
                pdf.Root.Metadata=stream
                pdf.save(target,fix_metadata_version=False)
            with pikepdf.open(target) as result:
                assert page_content(result)==original_pages, f'{path}: slide contents changed'
                assert str(result.docinfo['/Title'])==item['title']
                assert str(result.docinfo['/Author'])==data['name']
                assert str(result.docinfo['/PresentationYear'])==str(year)
                assert '/CreationDate' not in result.docinfo
                xmp=ET.fromstring(result.Root.Metadata.read_bytes())
                assert xmp.find('.//dc:title/rdf:Alt/rdf:li',NS).text==item['title']
                assert xmp.find('.//dc:creator/rdf:Seq/rdf:li',NS).text==data['name']
                assert xmp.find('.//presentation:year',NS).text==str(year)
            target.replace(path)
            audit.append({'slug':item['slug'],'title':item['title'],'author':data['name'],
                          'year':year,'pages':len(original_pages),'pageContentUnchanged':True})
            print(item['slug'],year,len(original_pages),'pages; Info + XMP verified',flush=True)
        finally:
            target.unlink(missing_ok=True)
    return audit


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--audit',type=Path)
    args=parser.parse_args()
    audit=update_all()
    if args.audit:
        args.audit.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
