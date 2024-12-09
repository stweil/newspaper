#!/usr/bin/env python3

import datetime
import sys

import yaml
from lxml import etree


def create_newspaper_year_mets(config, year) -> str:
    """
    Create anchor METS/MODS XML for newspaper titles

    Args:
        config: Configuration from YAML file
        year: Year for METS file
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
    zdb_original = config["zdb_original"]
    url_base = config["url_base"]
    urn = config["urn"]
    pages = config["pages"]

    mets = etree.Element("mets", nsmap=nsmap)

    # Add MODS section
    dmdSec = etree.SubElement(mets, "dmdSec", ID="dmd_01")
    mdWrap = etree.SubElement(dmdSec, "mdWrap", MDTYPE="MODS")
    xmlData = etree.SubElement(mdWrap, "xmlData")
    mods = etree.SubElement(xmlData, "{http://www.loc.gov/mods/v3}mods")

    related_item = etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}relatedItem", type="host"
    )
    title_info = etree.SubElement(
        related_item, "{http://www.loc.gov/mods/v3}titleInfo"
    )
    etree.SubElement(title_info, "{http://www.loc.gov/mods/v3}title").text = (
        title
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
    etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}identifier", type="urn"
    ).text = urn
    etree.SubElement(mods, "{http://www.loc.gov/mods/v3}part", order=f"{year}")

    # Administrative Metadaten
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
    # date_issued_start.text = start_date

    date_issued_end = etree.SubElement(
        origin_info,
        "{http://www.loc.gov/mods/v3}dateIssued",
        encoding="iso8601",
        point="end",
    )
    # date_issued_end.text = end_date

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
        TYPE="newspaper",
        LABEL=title,
    )
    etree.SubElement(
        div_newspaper,
        "{http://www.loc.gov/METS/}mptr",
        attrib={
            "LOCTYPE": "URL",
            "{http://www.w3.org/1999/xlink}href": f"http://digital.ladenburg.world/{url_base}/mets.xml",
        },
    )
    id = id + 1
    div_year = etree.SubElement(
        div_newspaper,
        "{http://www.loc.gov/METS/}div",
        ID=f"log_{id:03d}",
        DMDID="dmd_01",
        ADMID="amd_001",
        TYPE="year",
        ORDERLABEL=f"{year}",
    )
    months = set()
    pages_year = []
    for page in pages:
        date = datetime.datetime.strptime(page["date"], "%Y-%m-%d")
        if date.year == year:
            months.add(date.month)
            pages_year.append(page)
    # print(f'{pages_year}')
    for month in sorted(list(months)):
        # print(f"{year}-{month:02d}")
        id = id + 1
        div_month = etree.SubElement(
            div_year,
            "{http://www.loc.gov/METS/}div",
            ID=f"log_{id:03d}",
            TYPE="month",
            LABEL=f"{month:02d}.{year}",
            ORDERLABEL=f"{year}-{month:02d}",
        )
        days = set()
        pages_month = []
        for page in pages_year:
            date = datetime.datetime.strptime(page["date"], "%Y-%m-%d")
            if date.month == month:
                days.add(date.day)
                pages_month.append(page)

        for day in days:
            # print(f"{year}-{month:02d}-{day:02d}")
            id = id + 1
            issue_label = f"{day:02d}.{month:02d}.{year}"
            label = f"{day:02d}.{month:02d}.{year}"
            name = f"{year}{month:02d}{day:02d}"
            order = 1
            for page in pages_month:
                date = datetime.datetime.strptime(page["date"], "%Y-%m-%d")
                if date.day == day:
                    if "label" in page:
                        issue_label = page["label"]
                        order = order + 1
                        name = f"{name}-{order}"
                        print(f"{label=}")
                    div_day = etree.SubElement(
                        div_month,
                        "{http://www.loc.gov/METS/}div",
                        ID=f"log_{id:03d}",
                        TYPE="day",
                        LABEL=label,
                        ORDERLABEL=f"{year}-{month:02d}-{day:02d}",
                    )
                    div_issue = etree.SubElement(
                        div_day,
                        "{http://www.loc.gov/METS/}div",
                        TYPE="issue",
                        LABEL=issue_label,
                        ORDER=f"{order}",
                    )
                    etree.SubElement(
                        div_issue,
                        "{http://www.loc.gov/METS/}mptr",
                        attrib={
                            "LOCTYPE": "URL",
                            "{http://www.w3.org/1999/xlink}href": f"http://digital.ladenburg.world/{url_base}/mets_{name}.xml",
                        },
                    )

    xml = etree.tostring(mets, pretty_print=True, encoding="unicode")

    # Save to file
    with open(f"{url_base}/mets_{year}.xml", "w", encoding="utf-8") as f:
        f.write(xml)

    return xml


def load_yaml_config(yaml_path):
    """Load YAML configuration file."""
    with open(yaml_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def create_newspaper_mets(config):
    pages = config["pages"]
    years = []
    years = sorted(
        set(
            [
                datetime.datetime.strptime(page["date"], "%Y-%m-%d").year
                for page in pages
            ]
        )
    )
    for year in years:
        print(f"{year=}")
        create_newspaper_year_mets(config, year)


# Example usage:
def main():
    if len(sys.argv) != 2:
        print("Usage: python script.py config.yaml")
        sys.exit(1)

    # Load config
    config = load_yaml_config(sys.argv[1])

    create_newspaper_mets(config)


if __name__ == "__main__":
    main()
