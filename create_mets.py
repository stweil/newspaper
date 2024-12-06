#!/usr/bin/env python3

from lxml import etree

def create_newspaper_mets(issue_date: str, publisher: str, title: str, identifier: str, 
                         issue_number: str, num_pages: int, 
                         image_files: list[str], alto_files: list[str]) -> str:
    """
    Create METS/MODS XML for newspaper issues
    """
    nsmap = {
        None: "http://www.loc.gov/METS/",
        "mods": "http://www.loc.gov/mods/v3",
        "xlink": "http://www.w3.org/1999/xlink"
    }

    # Root element
    mets = etree.Element("{http://www.loc.gov/METS/}mets", nsmap=nsmap)

    # DMD Section with MODS
    dmdSec = etree.SubElement(mets, "{http://www.loc.gov/METS/}dmdSec", ID="dmd_0001")
    mdWrap = etree.SubElement(dmdSec, "{http://www.loc.gov/METS/}mdWrap", MDTYPE="MODS")
    xmlData = etree.SubElement(mdWrap, "{http://www.loc.gov/METS/}xmlData")
    mods = etree.SubElement(xmlData, "{http://www.loc.gov/mods/v3}mods")

    # Add typeOfResource
    type_of_resource = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}typeOfResource")
    type_of_resource.text = "text"

    # Add MODS elements
    origin_info = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}originInfo", eventType="publication")
    etree.SubElement(origin_info, "{http://www.loc.gov/mods/v3}dateIssued").text = issue_date
    origin_info = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}originInfo", eventType="digitization")
    etree.SubElement(origin_info, "{http://www.loc.gov/mods/v3}dateIssued").text = "2024-12-06"
    etree.SubElement(origin_info, "{http://www.loc.gov/mods/v3}publisher").text = publisher
 
    title_info = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}titleInfo")
    etree.SubElement(title_info, "{http://www.loc.gov/mods/v3}title").text = title

    # Identifier
    id_element = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}identifier", type="local")
    id_element.text = identifier
 
    # Issue number
    part = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}part")
    detail = etree.SubElement(part, "{http://www.loc.gov/mods/v3}detail", type="issue")
    number = etree.SubElement(detail, "{http://www.loc.gov/mods/v3}number")
    number.text = issue_number

    # File Section
    fileSec = etree.SubElement(mets, "{http://www.loc.gov/METS/}fileSec")

    # Images FileGrp
    fileGrp_images = etree.SubElement(fileSec, "{http://www.loc.gov/METS/}fileGrp", USE="DEFAULT")
    for i, image in enumerate(image_files, 1):
        file_elem = etree.SubElement(fileGrp_images, "{http://www.loc.gov/METS/}file", 
                                   ID=f"FILE_{i:04d}_DEFAULT",
                                   MIMETYPE="image/jpeg")
        flocat = etree.SubElement(file_elem, "{http://www.loc.gov/METS/}FLocat", 
                                attrib={
                                    "LOCTYPE": "URL",
                                    "{http://www.w3.org/1999/xlink}href": image
                                })

    # ALTO FileGrp
    fileGrp_alto = etree.SubElement(fileSec, "{http://www.loc.gov/METS/}fileGrp", USE="FULLTEXT")
    for i, alto in enumerate(alto_files, 1):
        file_elem = etree.SubElement(fileGrp_alto, "{http://www.loc.gov/METS/}file", 
                                   ID=f"FILE_{i:04d}_FULLTEXT",
                                   MIMETYPE="text/xml")
        flocat = etree.SubElement(file_elem, "{http://www.loc.gov/METS/}FLocat", 
                                attrib={
                                    "LOCTYPE": "URL",
                                    "{http://www.w3.org/1999/xlink}href": alto
                                })

    # Add structMap
    structMap = etree.SubElement(mets, "{http://www.loc.gov/METS/}structMap", TYPE="PHYSICAL")
    div_sequence = etree.SubElement(structMap, "{http://www.loc.gov/METS/}div", ID="PHYS_0000", TYPE="physSequence")
    for i in range(1, num_pages + 1):
         div_page = etree.SubElement(div_sequence, "{http://www.loc.gov/METS/}div", ID=f"PHYS_{i:04d}", ORDER=f"{i}", TYPE="page")
         etree.SubElement(div_page, "{http://www.loc.gov/METS/}fptr", FILEID=f"FILE_{i:04d}_DEFAULT")
         etree.SubElement(div_page, "{http://www.loc.gov/METS/}fptr", FILEID=f"FILE_{i:04d}_FULLTEXT")

    #       <mets:div CONTENTIDS="urn:nbn:de:dieIstNichtEcht" ID="PHYS_0001" ORDER="1" ORDERLABEL="I" TYPE="page">
    #           <mets:fptr FILEID="FILE_0001_DEFAULT" />
    #           <mets:fptr FILEID="FILE_0001_FULLTEXT" />
    #           <mets:fptr FILEID="FILE_0001_THUMBS" />
    #       </mets:div>

    return mets
    # return etree.tostring(mets, pretty_print=True, encoding='unicode')


# Example usage
images = [f"images/page_{i:04d}.jpg" for i in range(1, 4)]
altos = [f"alto/page_{i:04d}.xml" for i in range(1, 4)]

mets = create_newspaper_mets(
    issue_date="1900-01-01",
    publisher="Stadtarchiv Ladenburg",
    title="Ladenburger Wochenblatt",
    identifier="NEWS_19000101",
    issue_number="42",
    num_pages=4,
    image_files=images,
    alto_files=altos
)

xml = etree.tostring(mets, pretty_print=True, encoding='unicode')
print(xml)

tree = etree.ElementTree(mets)

# Write the tree to a file, specifying the encoding and declaring XML version.
tree.write('output1.xml', pretty_print=True, encoding='UTF-8', xml_declaration=True)

with open('output2.xml', 'w', encoding='utf-8') as f:
    f.write(xml)
