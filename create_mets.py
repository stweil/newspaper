#!/usr/bin/env python3

import datetime
import sys

import yaml
from lxml import etree


def create_issue_mets(config: str, page: str, num_pages: int) -> str:
    """
    Create METS/MODS XML for newspaper issues
    """

    # print(f'{config=}')
    # print(f'{page=}')
    publisher = config["publisher_digital"]
    title = config["title"]
    url_base = config["url_base"]
    urn = config["urn"]
    zdb_id = config["zdb_id"]
    zdb_original = config["zdb_original"]
    issue_date = page["date"]
    index = page["index"]
    year = issue_date[:4]
    dir = page["dir"]
    issue_date_formatted = datetime.datetime.strptime(
        issue_date, "%Y-%m-%d"
    ).strftime("%d. %B %Y")
    url = f"https://digital.ladenburg.world/{url_base}"

    nsmap = {
        None: "http://www.loc.gov/METS/",
        "mods": "http://www.loc.gov/mods/v3",
        "xlink": "http://www.w3.org/1999/xlink",
        "dv": "http://dfg-viewer.de/",
    }

    # Root element
    mets = etree.Element("{http://www.loc.gov/METS/}mets", nsmap=nsmap)

    # DMD Section with MODS
    dmdSec = etree.SubElement(
        mets, "{http://www.loc.gov/METS/}dmdSec", ID="dmd_0001"
    )
    mdWrap = etree.SubElement(
        dmdSec, "{http://www.loc.gov/METS/}mdWrap", MDTYPE="MODS"
    )
    xmlData = etree.SubElement(mdWrap, "{http://www.loc.gov/METS/}xmlData")
    mods = etree.SubElement(xmlData, "{http://www.loc.gov/mods/v3}mods")

    # Add typeOfResource
    type_of_resource = etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}typeOfResource"
    )
    type_of_resource.text = "text"

    # Add MODS elements
    origin_info = etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}originInfo", eventType="publication"
    )
    etree.SubElement(
        origin_info,
        "{http://www.loc.gov/mods/v3}dateIssued",
        encoding="iso8601",
    ).text = issue_date
    origin_info = etree.SubElement(
        mods,
        "{http://www.loc.gov/mods/v3}originInfo",
        eventType="digitization",
    )
    etree.SubElement(
        origin_info,
        "{http://www.loc.gov/mods/v3}dateCaptured",
        encoding="iso8601",
    ).text = "2024-12-06"
    etree.SubElement(
        origin_info, "{http://www.loc.gov/mods/v3}publisher"
    ).text = publisher

    language = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}language")
    etree.SubElement(
        language,
        "{http://www.loc.gov/mods/v3}languageTerm",
        authority="iso639-2b",
        type="code",
    ).text = "ger"
    etree.SubElement(
        language,
        "{http://www.loc.gov/mods/v3}scriptTerm",
        authority="iso15924",
        type="code",
    ).text = "Latn"

    physicalDescription = etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}physicalDescription"
    )
    etree.SubElement(
        physicalDescription, "{http://www.loc.gov/mods/v3}extent"
    ).text = f"{num_pages} Seiten"

    related_item = etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}relatedItem", type="host"
    )
    record_info = etree.SubElement(
        related_item, "{http://www.loc.gov/mods/v3}recordInfo"
    )
    etree.SubElement(
        record_info,
        "{http://www.loc.gov/mods/v3}recordIdentifier",
        source="fixme",
    ).text = "749501820"
    etree.SubElement(
        related_item, "{http://www.loc.gov/mods/v3}identifier", type="zdb"
    ).text = zdb_id
    related_item_original = etree.SubElement(
        related_item,
        "{http://www.loc.gov/mods/v3}relatedItem",
        type="original",
    )
    etree.SubElement(
        related_item_original,
        "{http://www.loc.gov/mods/v3}identifier",
        type="zdb",
    ).text = zdb_original
    title_info = etree.SubElement(
        related_item, "{http://www.loc.gov/mods/v3}titleInfo"
    )
    etree.SubElement(title_info, "{http://www.loc.gov/mods/v3}title").text = (
        title
    )

    # Identifier
    id_element = etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}identifier", type="urn"
    )
    id_element.text = urn
    """
    id_element = etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}identifier", type="local"
    )
    etree.SubElement(
        id_element, "{http://www.loc.gov/mods/v3}identifier", type="zdb"
    ).text = zdb_id
    """

    accessCondition = etree.SubElement(
        mods,
        "{http://www.loc.gov/mods/v3}accessCondition",
        type="use and reproduction",
        attrib={
            "{http://www.w3.org/1999/xlink}href": "https://creativecommons.org/publicdomain/mark/1.0/"
        },
    )
    accessCondition.text = "Public Domain Mark 1.0"
    accessCondition = etree.SubElement(
        mods,
        "{http://www.loc.gov/mods/v3}accessCondition",
        type="restriction on access",
        attrib={
            "{http://www.w3.org/1999/xlink}href": "http://purl.org/coar/access_right/c_abf2",
            "displayLabel": "Access Status",
        },
    )
    accessCondition.text = "open access"

    # Issue number
    part = etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}part", order="1879021702"
    )
    detail = etree.SubElement(
        part, "{http://www.loc.gov/mods/v3}detail", type="issue"
    )
    number = etree.SubElement(detail, "{http://www.loc.gov/mods/v3}number")
    number.text = issue_date_formatted

    record_info = etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}recordInfo"
    )
    etree.SubElement(
        record_info,
        "{http://www.loc.gov/mods/v3}recordIdentifier",
        source="gbv",
    ).text = "749501820"

    amd_sec = etree.SubElement(
        mets, "{http://www.loc.gov/METS/}amdSec", ID="amd_01"
    )
    rights_md = etree.SubElement(
        amd_sec, "{http://www.loc.gov/METS/}rightsMD", ID="rights_01"
    )
    md_wrap = etree.SubElement(
        rights_md,
        "{http://www.loc.gov/METS/}mdWrap",
        MDTYPE="OTHER",
        OTHERMDTYPE="DVRIGHTS",
    )
    xml_data = etree.SubElement(md_wrap, "{http://www.loc.gov/METS/}xmlData")
    rights = etree.SubElement(xml_data, "{http://dfg-viewer.de/}rights")

    etree.SubElement(rights, "{http://dfg-viewer.de/}owner").text = (
        "Stadt Ladenburg"
    )
    etree.SubElement(rights, "{http://dfg-viewer.de/}ownerLogo").text = (
        "https://www.ladenburg.de/assets/Themes/website/images/logo.svg"
    )
    etree.SubElement(rights, "{http://dfg-viewer.de/}ownerSiteURL").text = (
        "https://www.ladenburg.de/"
    )
    etree.SubElement(rights, "{http://dfg-viewer.de/}ownerContact").text = (
        "digital@ladenburg.world"
    )
    etree.SubElement(rights, "{http://dfg-viewer.de/}license").text = (
        "https://creativecommons.org/publicdomain/mark/1.0/"
    )
    dv_links = etree.SubElement(rights, "{http://dfg-viewer.de/}links")
    etree.SubElement(dv_links, "{http://dfg-viewer.de/}sru").text = (
        "https://digital.ladenburg.world/sru"
    )

    # File Section
    fileSec = etree.SubElement(mets, "{http://www.loc.gov/METS/}fileSec")

    # Images FileGrp
    fileGrp_images = etree.SubElement(
        fileSec, "{http://www.loc.gov/METS/}fileGrp", USE="DEFAULT"
    )
    for i in range(num_pages):
        file_elem = etree.SubElement(
            fileGrp_images,
            "{http://www.loc.gov/METS/}file",
            ID=f"FILE_{i + 1:04d}_DEFAULT",
            MIMETYPE="image/jpeg",
        )
        etree.SubElement(
            file_elem,
            "{http://www.loc.gov/METS/}FLocat",
            attrib={
                "LOCTYPE": "URL",
                "{http://www.w3.org/1999/xlink}href": f"{url}/{dir}/default/{dir}-{i + index - 1:03d}.jpg",
            },
        )

    # ALTO FileGrp
    fileGrp_alto = etree.SubElement(
        fileSec, "{http://www.loc.gov/METS/}fileGrp", USE="FULLTEXT"
    )
    for i in range(num_pages):
        file_elem = etree.SubElement(
            fileGrp_alto,
            "{http://www.loc.gov/METS/}file",
            ID=f"FILE_{i + 1:04d}_FULLTEXT",
            MIMETYPE="text/xml",
        )
        etree.SubElement(
            file_elem,
            "{http://www.loc.gov/METS/}FLocat",
            attrib={
                "LOCTYPE": "URL",
                "{http://www.w3.org/1999/xlink}href": f"{url}/{dir}/alto/{dir}-{i + index - 1:03d}.xml",
            },
        )

    fileGrp_images = etree.SubElement(
        fileSec, "{http://www.loc.gov/METS/}fileGrp", USE="THUMBS"
    )
    for i in range(num_pages):
        file_elem = etree.SubElement(
            fileGrp_images,
            "{http://www.loc.gov/METS/}file",
            ID=f"FILE_{i + 1:04d}_THUMBS",
            MIMETYPE="image/jpeg",
        )
        etree.SubElement(
            file_elem,
            "{http://www.loc.gov/METS/}FLocat",
            attrib={
                "LOCTYPE": "URL",
                "{http://www.w3.org/1999/xlink}href": f"{url}/{dir}/thumbs/{dir}-{i + index - 1:03d}.jpg",
            },
        )

    # Add logical structMap
    structMap = etree.SubElement(
        mets, "{http://www.loc.gov/METS/}structMap", TYPE="LOGICAL"
    )
    div_newspaper = etree.SubElement(
        structMap,
        "{http://www.loc.gov/METS/}div",
        ID="log_001",
        TYPE="newspaper",
        LABEL=title,
    )
    etree.SubElement(
        div_newspaper,
        "{http://www.loc.gov/METS/}mptr",
        attrib={
            "LOCTYPE": "URL",
            "{http://www.w3.org/1999/xlink}href": f"{url}/mets.xml",
        },
    )
    div_year = etree.SubElement(
        div_newspaper,
        "{http://www.loc.gov/METS/}div",
        ID="log_002",
        TYPE="year",
        LABEL=f"Jahrgang {issue_date[:4]}",
        ORDERLABEL=issue_date[:4],
    )
    etree.SubElement(
        div_year,
        "{http://www.loc.gov/METS/}mptr",
        attrib={
            "LOCTYPE": "URL",
            "{http://www.w3.org/1999/xlink}href": f"{url}/mets_{year}.xml",
        },
    )
    div_month = etree.SubElement(
        div_year,
        "{http://www.loc.gov/METS/}div",
        ID="log_003",
        TYPE="month",
        ORDERLABEL=issue_date[:7],
    )
    div_day = etree.SubElement(
        div_month,
        "{http://www.loc.gov/METS/}div",
        ID="log_004",
        TYPE="day",
        ORDERLABEL=issue_date,
    )
    etree.SubElement(
        div_day,
        "{http://www.loc.gov/METS/}div",
        ID="log_005",
        ADMID="amd_01",
        DMDID="dmd_0001",
        TYPE="issue",
        LABEL=issue_date_formatted,
        ORDERLABEL=issue_date,
    )

    # Add physical structMap
    structMap = etree.SubElement(
        mets, "{http://www.loc.gov/METS/}structMap", TYPE="PHYSICAL"
    )
    div_sequence = etree.SubElement(
        structMap,
        "{http://www.loc.gov/METS/}div",
        ID="PHYS_0000",
        TYPE="physSequence",
    )
    for i in range(1, num_pages + 1):
        div_page = etree.SubElement(
            div_sequence,
            "{http://www.loc.gov/METS/}div",
            ID=f"PHYS_{i:04d}",
            ORDER=f"{i}",
            TYPE="page",
        )
        etree.SubElement(
            div_page,
            "{http://www.loc.gov/METS/}fptr",
            FILEID=f"FILE_{i:04d}_DEFAULT",
        )
        etree.SubElement(
            div_page,
            "{http://www.loc.gov/METS/}fptr",
            FILEID=f"FILE_{i:04d}_FULLTEXT",
        )
        etree.SubElement(
            div_page,
            "{http://www.loc.gov/METS/}fptr",
            FILEID=f"FILE_{i:04d}_THUMBS",
        )

    structLink = etree.SubElement(mets, "{http://www.loc.gov/METS/}structLink")
    for i in range(1, num_pages + 1):
        etree.SubElement(
            structLink,
            "{http://www.loc.gov/METS/}smLink",
            attrib={
                "{http://www.w3.org/1999/xlink}to": f"PHYS_{i:04d}",
                "{http://www.w3.org/1999/xlink}from": "log_005",
            },
        )

    xml = etree.tostring(mets, pretty_print=True, encoding="unicode")

    # with open(f'{url_base}/mets_{year}.xml', 'w', encoding='utf-8') as f:
    #    f.write(xml)

    tree = etree.ElementTree(mets)

    # Write the tree to a file,
    # specifying the encoding and declaring XML version.
    date_short = issue_date.replace("-", "")
    tree.write(
        f"{url_base}/mets_{date_short}.xml",
        pretty_print=True,
        encoding="UTF-8",
        xml_declaration=True,
    )

    return xml


def load_yaml_config(yaml_path):
    """Load YAML configuration file."""
    with open(yaml_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def create_newspaper_mets(config):
    pages = config["pages"]
    for page in pages:
        # print(f'{year=}')
        create_issue_mets(config, page, 4)


def main():
    if len(sys.argv) != 2:
        print("Usage: python script.py config.yaml")
        sys.exit(1)

    # Load config
    config = load_yaml_config(sys.argv[1])

    create_newspaper_mets(config)


if __name__ == "__main__":
    main()
