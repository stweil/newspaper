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
    etree.SubElement(origin_info, "{http://www.loc.gov/mods/v3}dateCaptured").text = "2024-12-06"
    etree.SubElement(origin_info, "{http://www.loc.gov/mods/v3}publisher").text = publisher

    language = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}language")
    etree.SubElement(language, "{http://www.loc.gov/mods/v3}languageTerm", authority="iso639-2b", type="code").text = "ger"
    etree.SubElement(language, "{http://www.loc.gov/mods/v3}scriptTerm", authority="iso15924", type="code").text = "Latn"

    related_item = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}relatedItem", type="host")
    record_info = etree.SubElement(related_item, "{http://www.loc.gov/mods/v3}recordInfo")
    etree.SubElement(record_info, "{http://www.loc.gov/mods/v3}recordIdentifier", source="gbv").text = "749501820"
    etree.SubElement(related_item, "{http://www.loc.gov/mods/v3}identifier", type="zdb").text = "2746698-X"
    related_item_original = etree.SubElement(related_item, "{http://www.loc.gov/mods/v3}relatedItem", type="original")
    etree.SubElement(related_item_original, "{http://www.loc.gov/mods/v3}identifier", type="zdb").text = "9304-X"
    title_info = etree.SubElement(related_item, "{http://www.loc.gov/mods/v3}titleInfo")
    etree.SubElement(title_info, "{http://www.loc.gov/mods/v3}title").text = title

    # Identifier
    id_element = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}identifier", type="urn")
    id_element.text = identifier
    id_element = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}identifier", type="local")
    etree.SubElement(id_element, "{http://www.loc.gov/mods/v3}identifier", type="zdb").text = '2746698-X'

    # Issue number
    part = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}part", order="1879021702")
    detail = etree.SubElement(part, "{http://www.loc.gov/mods/v3}detail", type="issue")
    number = etree.SubElement(detail, "{http://www.loc.gov/mods/v3}number")
    number.text = issue_number

    record_info = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}recordInfo")
    etree.SubElement(record_info, "{http://www.loc.gov/mods/v3}recordIdentifier", source="gbv").text = "749501820"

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

    """
            <mets:mptr LOCTYPE="URL" xlink:href="http://LinkZumMETSdatensatz.de/GA" />
            <mets:div ID="log_002" TYPE="year" LABEL="Jahrgang 1879" ORDERLABEL="1879">
                <mets:mptr LOCTYPE="URL" xlink:href="http://LinkZumMETSdatensatz.de/Jahrgang" />
                <mets:div ID="log_003" TYPE="month" ORDERLABEL="1879-02">
                    <mets:div ID="log_004" TYPE="day" ORDERLABEL="1879-02-17">
                        <mets:div ID="log_005" ADMID="amd_01" DMDID="dmd_0001" TYPE="issue" ORDERLABEL="1879-02-17" LABEL="17. Februar 1879, Mittagsausgabe">
                            <mets:div ID="log_025" TYPE="section" LABEL="Aus der Region" />
                            <mets:div ID="log_026" TYPE="section" LABEL="Unser Kummerkasten" />
                            <mets:div ID="log_027" TYPE="section" LABEL="Vermischte Nachrichten">
                                <mets:div ID="log_030" DMDID="dmd_0002" TYPE="article" LABEL="Sieben auf einen Streich" />
                                <mets:div ID="log_031" DMDID="dmd_0003" TYPE="article" LABEL="Der Bürgermeister wacht" />
                                <mets:div ID="log_032" DMDID="dmd_0004" TYPE="article" LABEL="Kein Haus - kein Herd" />
                            </mets:div>
                            <mets:div ID="log_028" TYPE="section" LABEL="Anzeigen" />
                        </mets:div>
                    </mets:div>
                </mets:div>
            </mets:div>
    """

    # Add logical structMap
    structMap = etree.SubElement(mets, "{http://www.loc.gov/METS/}structMap", TYPE="LOGICAL")
    div_newspaper = etree.SubElement(structMap, "{http://www.loc.gov/METS/}div", ID="log_001", TYPE="newspaper", LABEL=title)
    etree.SubElement(div_newspaper, "{http://www.loc.gov/METS/}mptr",
                     attrib={
                         "LOCTYPE": "URL",
                         "{http://www.w3.org/1999/xlink}href": "http://Fixme"
                    })
    div_year = etree.SubElement(div_newspaper, "{http://www.loc.gov/METS/}div", ID="log_002", TYPE="year", LABEL="Jahrgang Fixme", ORDERLABEL="Fixme")
    etree.SubElement(div_year, "{http://www.loc.gov/METS/}mptr",
                     attrib={
                         "LOCTYPE": "URL",
                         "{http://www.w3.org/1999/xlink}href": "http://Fixme"
                    })
    div_month = etree.SubElement(div_year, "{http://www.loc.gov/METS/}div", ID="log_003", TYPE="month", ORDERLABEL="Fixme")
    div_day = etree.SubElement(div_month, "{http://www.loc.gov/METS/}div", ID="log_004", TYPE="day", ORDERLABEL="Fixme")
    div_issue = etree.SubElement(div_day, "{http://www.loc.gov/METS/}div", ID="log_005", ADMID="amd_01", DMDID="dmd_0001", TYPE="issue", LABEL="Fixme", ORDERLABEL="Fixme")

    # Add physical structMap
    structMap = etree.SubElement(mets, "{http://www.loc.gov/METS/}structMap", TYPE="PHYSICAL")
    div_sequence = etree.SubElement(structMap, "{http://www.loc.gov/METS/}div", ID="PHYS_0000", TYPE="physSequence")
    for i in range(1, num_pages + 1):
         div_page = etree.SubElement(div_sequence, "{http://www.loc.gov/METS/}div", ID=f"PHYS_{i:04d}", ORDER=f"{i}", TYPE="page")
         etree.SubElement(div_page, "{http://www.loc.gov/METS/}fptr", FILEID=f"FILE_{i:04d}_DEFAULT")
         etree.SubElement(div_page, "{http://www.loc.gov/METS/}fptr", FILEID=f"FILE_{i:04d}_FULLTEXT")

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
