#!/usr/bin/env python3

import sys

import yaml
from lxml import etree


def create_newspaper_anchor_mets(config) -> str:
    """
    Create anchor METS/MODS XML for newspaper titles

    Args:
        title: Newspaper title
        publisher: Publisher name
        identifier: Identifier for the newspaper
        start_date: Start date of publication (YYYY-MM-DD)
        end_date: End date of publication (YYYY-MM-DD), if applicable
    """
    nsmap = {
        None: "http://www.loc.gov/METS/",
        "mods": "http://www.loc.gov/mods/v3",
        "xlink": "http://www.w3.org/1999/xlink",
        "dv": "http://dfg-viewer.de/",
    }

    title = config["title"]
    publisher = config["publisher"]
    identifier = config["identifier"]
    zdb_id = config["zdb_id"]
    url_base = config["url_base"]
    start_date = config["start_date"]
    end_date = config["end_date"]
    years = config["years"]

    mets = etree.Element("mets", nsmap=nsmap)

    # Add MODS section
    dmdSec = etree.SubElement(mets, "dmdSec", ID="dmd_01")
    mdWrap = etree.SubElement(dmdSec, "mdWrap", MDTYPE="MODS")
    xmlData = etree.SubElement(mdWrap, "xmlData")
    mods = etree.SubElement(xmlData, "{http://www.loc.gov/mods/v3}mods")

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
        "https://digital.ladenburg.world/logo.svg"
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

    # Resource type
    type_of_resource = etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}typeOfResource"
    )
    type_of_resource.text = "text"

    # Genre
    genre = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}genre")
    genre.text = "newspaper"

    # Title info
    title_info = etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}titleInfo"
    )
    etree.SubElement(title_info, "{http://www.loc.gov/mods/v3}title").text = (
        title
    )

    # Origin info
    origin_info = etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}originInfo", eventType="publication"
    )
    place = etree.SubElement(origin_info, "{http://www.loc.gov/mods/v3}place")
    etree.SubElement(place, "{http://www.loc.gov/mods/v3}placeTerm").text = (
        "Ladenburg"
    )
    etree.SubElement(
        origin_info, "{http://www.loc.gov/mods/v3}publisher"
    ).text = publisher
    etree.SubElement(
        origin_info, "{http://www.loc.gov/mods/v3}displayDate"
    ).text = "von-bis"

    # Date range
    date_issued_start = etree.SubElement(
        origin_info,
        "{http://www.loc.gov/mods/v3}dateIssued",
        encoding="iso8601",
        point="start",
    )
    date_issued_start.text = start_date

    if end_date:
        date_issued_end = etree.SubElement(
            origin_info,
            "{http://www.loc.gov/mods/v3}dateIssued",
            encoding="iso8601",
            point="end",
        )
        date_issued_end.text = end_date
    """
    """

    # Language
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

    # Identifier
    id_element = etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}identifier", type="local"
    )
    id_element.text = identifier

    related_item = etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}relatedItem", type="host"
    )
    """
    record_info = etree.SubElement(
        related_item, "{http://www.loc.gov/mods/v3}recordInfo"
    )
    etree.SubElement(
        record_info,
        "{http://www.loc.gov/mods/v3}recordIdentifier",
        source="fixme",
    ).text = "749501820"
    """
    etree.SubElement(
        related_item, "{http://www.loc.gov/mods/v3}identifier", type="zdb"
    ).text = zdb_id

    # Required empty structMap
    structMap = etree.SubElement(mets, "structMap", TYPE="LOGICAL")
    id = 1
    div_newspaper = etree.SubElement(
        structMap,
        "{http://www.loc.gov/METS/}div",
        ID=f"log_{id:03d}",
        ADMID="amd_001",
        DMDID="dmd_01",
        TYPE="newspaper",
        LABEL=title,
    )
    for year in years:
        id = id + 1
        div_year = etree.SubElement(
            div_newspaper,
            "{http://www.loc.gov/METS/}div",
            ID=f"log_{id:03d}",
            TYPE="year",
            LABEL=f"{year}",
            ORDERLABEL=f"{year}",
        )
        etree.SubElement(
            div_year,
            "{http://www.loc.gov/METS/}mptr",
            attrib={
                "LOCTYPE": "URL",
                "{http://www.w3.org/1999/xlink}href": f"http://digital.ladenburg.world/{url_base}/mets_{year}.xml",
            },
        )

    return etree.tostring(mets, pretty_print=True, encoding="unicode")


def load_yaml_config(yaml_path):
    """Load YAML configuration file."""
    with open(yaml_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


# Example usage:
def main():
    if len(sys.argv) != 2:
        print("Usage: python script.py config.yaml")
        sys.exit(1)

    # Load config
    config = load_yaml_config(sys.argv[1])

    anchor_xml = create_newspaper_anchor_mets(config)

    # Save to file
    with open("anchor.xml", "w", encoding="utf-8") as f:
        f.write(anchor_xml)


if __name__ == "__main__":
    main()
