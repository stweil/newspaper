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
    mets = etree.Element("mets", nsmap=nsmap)

    # DMD Section with MODS
    dmdSec = etree.SubElement(mets, "dmdSec", ID="dmd_0001")
    mdWrap = etree.SubElement(dmdSec, "mdWrap", MDTYPE="MODS")
    xmlData = etree.SubElement(mdWrap, "xmlData")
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
    fileSec = etree.SubElement(mets, "fileSec")

    # Images FileGrp
    fileGrp_images = etree.SubElement(fileSec, "fileGrp", USE="DEFAULT")
    for i, image in enumerate(image_files, 1):
        file_elem = etree.SubElement(fileGrp_images, "file", 
                                   ID=f"FILE_{i:04d}_DEFAULT",
                                   MIMETYPE="image/jpeg")
        flocat = etree.SubElement(file_elem, "FLocat", 
                                attrib={
                                    "LOCTYPE": "URL",
                                    "{http://www.w3.org/1999/xlink}href": image
                                })

    # ALTO FileGrp
    fileGrp_alto = etree.SubElement(fileSec, "fileGrp", USE="FULLTEXT")
    for i, alto in enumerate(alto_files, 1):
        file_elem = etree.SubElement(fileGrp_alto, "file", 
                                   ID=f"FILE_{i:04d}_FULLTEXT",
                                   MIMETYPE="text/xml")
        flocat = etree.SubElement(file_elem, "FLocat", 
                                attrib={
                                    "LOCTYPE": "URL",
                                    "{http://www.w3.org/1999/xlink}href": alto
                                })

    # Add structMap
    structMap = etree.SubElement(mets, "structMap", TYPE="PHYSICAL")
    div_newspaper = etree.SubElement(structMap, "div", TYPE="NEWSPAPER")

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
