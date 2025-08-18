#!/usr/bin/env python3

"""
TODO: author
"""

import datetime
import locale
import os
import re
import sys

import lxml
import lxml.etree
import yaml
from lxml import etree
from typing import Any, List, Mapping

XmlElement = any

NSMAP = {
    # None: "http://www.loc.gov/METS/",
    "mets": "http://www.loc.gov/METS/",
    "mods": "http://www.loc.gov/mods/v3",
    "xlink": "http://www.w3.org/1999/xlink",
    "dv": "http://dfg-viewer.de/",
}


def urn_with_check_digit(urn: str) -> str:
    """
    Ergänzt eine URN um die Prüfziffer.

    Args:
        urn (str): Die URN ohne Prüfziffer.

    Returns:
        str: Die URN mit Prüfziffer (0-9).

    See also:
        https://nbn-resolving.de/nbnpruefziffer.php
        http://www.pruefziffernberechnung.de/U/URN.shtml
        https://www.dnb.de/DE/Professionell/Standardisierung/Standards/_content/urn.html
        https://d-nb.info/1029114455/34
    """

    werte = {
        "0": 1,
        "1": 2,
        "2": 3,
        "3": 4,
        "4": 5,
        "5": 6,
        "6": 7,
        "7": 8,
        "8": 9,
        "9": 41,
        ":": 17,
        "A": 18,
        "B": 14,
        "C": 19,
        "D": 15,
        "E": 16,
        "F": 21,
        "G": 22,
        "H": 23,
        "I": 24,
        "J": 25,
        "K": 42,
        "L": 26,
        "M": 27,
        "N": 13,
        "O": 28,
        "P": 29,
        "Q": 31,
        "R": 12,
        "S": 32,
        "T": 33,
        "U": 11,
        "V": 34,
        "W": 35,
        "X": 36,
        "Y": 37,
        "Z": 38,
        "-": 39,
    }

    s = ""
    for zeichen in urn.upper():
        s += f"{werte[zeichen]}"

    summe = 0
    gewichtung = 1
    for zeichen in s:
        summe += int(zeichen) * gewichtung
        gewichtung += 1

    return f"{urn}{(summe // int(s[-1])) % 10}"


# Root element
def mets_root(config: Mapping[str, str]) -> XmlElement:
    mets: XmlElement = lxml.etree.Element("{http://www.loc.gov/METS/}mets", nsmap=NSMAP)
    """
    <mets:metsHdr CREATEDATE="2021-08-18T06:08:19.000+02:00" LASTMODDATE="2024-01-14T14:53:24.177+01:00"/>
    <mets:metsHdr CREATEDATE="2020-05-18T14:58:57" LASTMODDATE="2024-04-22T08:57:50">
        <mets:agent OTHERTYPE="SOFTWARE" ROLE="CREATOR" TYPE="OTHER">
        <mets:name>Kitodo - kitodo-ugh-2.1.3-kitodo-ugh-2.1.1-11-g4b06eaa - 30−July−2019</mets:name>
        <mets:note>Kitodo</mets:note>
        </mets:agent>
    </mets:metsHdr>
    """
    if "createdate" in config:
        createdate = config["createdate"]
        lastmoddate = config["lastmoddate"]
        metsHdr = etree.SubElement(
            mets,
            "{http://www.loc.gov/METS/}metsHdr",
            CREATEDATE=f"{createdate}",
            LASTMODDATE=f"{lastmoddate}",
        )
        agent = etree.SubElement( # type: ignore
            metsHdr,
            "{http://www.loc.gov/METS/}agent",
            OTHERTYPE="SOFTWARE",
            ROLE="CREATOR",
            TYPE="OTHER",
        )
        etree.SubElement(agent, "{http://www.loc.gov/METS/}name").text = "create_mets" # type: ignore
    return mets # type: ignore


# Administrative Metadaten.
def mets_amdSec(config: Mapping[str, str]) -> XmlElement:
    amdSec = etree.Element("{http://www.loc.gov/METS/}amdSec", ID="amd_01") # type: ignore
    # Order is important here.
    amdSec.append(mets_rightsMD(config)) # type: ignore
    amdSec.append(mets_digiprovMD(config)) # type: ignore
    return amdSec # type: ignore


def mets_digiprovMD(config: Mapping[str, str]) -> XmlElement:
    digiprovMD = etree.Element("{http://www.loc.gov/METS/}digiprovMD", ID="digiprov_01") # type: ignore
    md_wrap = etree.SubElement( # type: ignore
        digiprovMD,
        "{http://www.loc.gov/METS/}mdWrap",
        MDTYPE="OTHER",
        OTHERMDTYPE="DVLINKS",
    )
    xml_data = etree.SubElement(md_wrap, "{http://www.loc.gov/METS/}xmlData") # type: ignore
    dv_links = etree.SubElement(xml_data, "{http://dfg-viewer.de/}links") # type: ignore
    etree.SubElement(dv_links, "{http://dfg-viewer.de/}presentation").text = config[ # type: ignore
        "url_base"
    ]
    return digiprovMD # type: ignore


def mets_rightsMD(config: Mapping[str, str]) -> XmlElement:
    """
    <mets:rightsMD ID="rights_01">
      <mets:mdWrap MDTYPE="OTHER" OTHERMDTYPE="DVRIGHTS">
        <mets:xmlData>
          <dv:rights>
            <dv:owner>Stadt Ladenburg</dv:owner>
            <dv:ownerLogo>https://www.ladenburg.de/assets/Themes/website/images/logo.svg</dv:ownerLogo>
            <dv:ownerSiteURL>https://www.ladenburg.de/</dv:ownerSiteURL>
            <dv:ownerContact>digital@ladenburg.world</dv:ownerContact>
            <dv:license>https://creativecommons.org/publicdomain/mark/1.0/</dv:license>
            <dv:links>
              <dv:sru>https://digital.ladenburg.de/sru</dv:sru>
            </dv:links>
          </dv:rights>
        </mets:xmlData>
      </mets:mdWrap>
    </mets:rightsMD>
    """
    rightsMD = etree.Element("{http://www.loc.gov/METS/}rightsMD", ID="rights_01") # type: ignore
    md_wrap = etree.SubElement( # type: ignore
        rightsMD,
        "{http://www.loc.gov/METS/}mdWrap",
        MDTYPE="OTHER",
        OTHERMDTYPE="DVRIGHTS",
    )
    xml_data = etree.SubElement(md_wrap, "{http://www.loc.gov/METS/}xmlData") # type: ignore
    rights = etree.SubElement(xml_data, "{http://dfg-viewer.de/}rights") # type: ignore
    etree.SubElement(rights, "{http://dfg-viewer.de/}owner").text = config["owner"] # type: ignore
    etree.SubElement(rights, "{http://dfg-viewer.de/}ownerLogo").text = config[ # type: ignore
        "owner_logo"
    ]
    etree.SubElement(rights, "{http://dfg-viewer.de/}ownerSiteURL").text = config[ # type: ignore
        "owner_site_url"
    ]
    etree.SubElement(rights, "{http://dfg-viewer.de/}ownerContact").text = config[ # type: ignore
        "owner_contact"
    ]
    etree.SubElement(rights, "{http://dfg-viewer.de/}license").text = config["license"] # type: ignore
    if "sru_url" in config:
        dv_links = etree.SubElement(rights, "{http://dfg-viewer.de/}links") # type: ignore
        etree.SubElement(dv_links, "{http://dfg-viewer.de/}sru").text = config[ # type: ignore
            "sru_url"
        ]
    return rightsMD # type: ignore


def mods_originInfo(config: Mapping[str, str]) -> XmlElement:
    """
    https://www.loc.gov/standards/mods/userguide/origininfo.html
    """

    origin_info = etree.Element( # type: ignore
        "{http://www.loc.gov/mods/v3}originInfo", eventType="publication"
    )
    place = etree.SubElement(origin_info, "{http://www.loc.gov/mods/v3}place") # type: ignore
    etree.SubElement(place, "{http://www.loc.gov/mods/v3}placeTerm").text = config[ # type: ignore
        "place"
    ]
    etree.SubElement(origin_info, "{http://www.loc.gov/mods/v3}publisher").text = ( # type: ignore
        config["publisher"]
    )
    """
    etree.SubElement(
        origin_info, "{http://www.loc.gov/mods/v3}displayDate"
    ).text = "von-bis"
    """
    return origin_info # type: ignore


def mods_language(config: Mapping[str, str]) -> XmlElement:
    """
    # Language
    https://www.loc.gov/standards/mods/userguide/language.html
    """
    language: XmlElement = etree.Element("{http://www.loc.gov/mods/v3}language")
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
    return language


def mods_name(config: Mapping[str, str]) -> XmlElement:
    """
    https://www.loc.gov/standards/mods/userguide/name.html
    <mods:name type="personal" authority="gnd">
      <mods:namePart type="family">Beckher</mods:namePart>
      <mods:namePart type="given">Daniel</mods:namePart>
      <mods:role>
        <mods:roleTerm authority="marcrelator" type="code">aut</mods:roleTerm>
      </mods:role>
    </mods:name>
    """
    name: XmlElement = etree.Element(
        "{http://www.loc.gov/mods/v3}name", type="personal", authority="gnd"
    )
    """
    # Optional: authority, nameIdentifier
    etree.SubElement(
        name, "{http://www.loc.gov/mods/v3}nameIdentifier", type="gnd"
    ).text = "0000"
    etree.SubElement(
        name, "{http://www.loc.gov/mods/v3}nameIdentifier", type="orcid"
    ).text = "0000"
    """
    etree.SubElement(
        name, "{http://www.loc.gov/mods/v3}namePart", type="family"
    ).text = "Weil"
    etree.SubElement(
        name, "{http://www.loc.gov/mods/v3}namePart", type="given"
    ).text = "Stefan"
    role = etree.SubElement(name, "{http://www.loc.gov/mods/v3}role")
    etree.SubElement(
        role,
        "{http://www.loc.gov/mods/v3}roleTerm",
        authority="marcrelator",
        type="code",
    ).text = "aut"
    return name


def create_newspaper_mets(config: Any, years: list[int]) -> None:
    """
    Create anchor METS/MODS XML for newspaper titles

    Args:
        config: Configuration for the newspaper
        years: List of years
    """

    url_base = config["url_base"]

    # Root element
    mets = mets_root(config)

    # Add MODS section
    dmdSec = etree.SubElement(mets, "{http://www.loc.gov/METS/}dmdSec", ID="dmd_01") # type: ignore
    mdWrap = etree.SubElement(dmdSec, "{http://www.loc.gov/METS/}mdWrap", MDTYPE="MODS")
    xmlData = etree.SubElement(mdWrap, "{http://www.loc.gov/METS/}xmlData")
    # https://www.loc.gov/standards/mods/
    mods = etree.SubElement(xmlData, "{http://www.loc.gov/mods/v3}mods")

    mets.append(mets_amdSec(config))

    # Kitodo uses classification for collections.
    # https://www.loc.gov/standards/mods/userguide/classification.html
    for collection in config["collections"]:
        etree.SubElement(
            mods,
            "{http://www.loc.gov/mods/v3}classification",
            authority=collection["authority"],
        ).text = collection["classification"]

    mods.append(mods_name(config))

    """
    # Kitodo can use relatedItem/title for collections.
    # https://www.loc.gov/standards/mods/userguide/relateditem.html
    relatedItem = etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}relatedItem", type="series"
    )
    titleInfo = etree.SubElement(relatedItem, "{http://www.loc.gov/mods/v3}titleInfo")
    etree.SubElement(titleInfo, "{http://www.loc.gov/mods/v3}title").text = config[
        "title"
    ]
    """

    # Resource type
    # https://www.loc.gov/standards/mods/userguide/typeofresource.html
    type_of_resource = etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}typeOfResource"
    )
    type_of_resource.text = "text"

    # Genre
    # https://www.loc.gov/standards/mods/userguide/genre.html
    genre = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}genre")
    genre.text = "newspaper"

    # Origin info
    origin_info = mods_originInfo(config)
    mods.append(origin_info)

    # Date range
    date_issued_start = etree.SubElement(
        origin_info,
        "{http://www.loc.gov/mods/v3}dateIssued",
        encoding="iso8601",
        point="start",
    )
    date_issued_start.text = config["start_date"]

    if "end_date" in config:
        date_issued_end = etree.SubElement(
            origin_info,
            "{http://www.loc.gov/mods/v3}dateIssued",
            encoding="iso8601",
            point="end",
        )
        date_issued_end.text = config["end_date"]

    mods.append(mods_language(config))

    # Identifier
    # https://www.loc.gov/standards/mods/userguide/identifier.html
    """
    id_element = etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}identifier", type="local"
    )
    id_element.text = config["identifier"]
    """

    record_info = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}recordInfo")
    # Kitodo uses recordIdentifier for OAI-PMH identifier.
    etree.SubElement(
        record_info,
        "{http://www.loc.gov/mods/v3}recordIdentifier",
        source="DE-ldb1",
    ).text = config["identifier"]
    etree.SubElement(
        record_info,
        "{http://www.loc.gov/mods/v3}recordIdentifier",
        source="zdb",
    ).text = config["zdb_id"]

    # https://www.loc.gov/standards/mods/userguide/titleinfo.html
    # Title info. Kitodo uses title, partNumber and partName.
    # https://www.loc.gov/standards/mods/userguide/titleinfo.html
    titleInfo = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}titleInfo")
    etree.SubElement(titleInfo, "{http://www.loc.gov/mods/v3}title").text = config[
        "title"
    ]

    # Required empty structMap
    structMap = etree.SubElement(
        mets, "{http://www.loc.gov/METS/}structMap", TYPE="LOGICAL"
    )
    id = 1
    div_newspaper = etree.SubElement(
        structMap,
        "{http://www.loc.gov/METS/}div",
        ID=f"log_{id:03d}",
        ADMID="amd_001",
        DMDID="dmd_01",
        TYPE="newspaper",
        LABEL=config["title"],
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
                "{http://www.w3.org/1999/xlink}href": f"{url_base}/mets{year}.xml",
            },
        )

    xml: str = etree.tostring(mets, pretty_print=True, encoding="unicode")

    # Save to file
    dir_base = re.search(r"//[^/]+/(.*)", url_base).group(1)
    with open(f"{dir_base}/mets.xml", "w", encoding="utf-8") as f:
        f.write(xml)


def create_newspaper_year_mets(config: Any, year: int) -> None:
    """
    Create anchor METS/MODS XML for newspaper titles

    Args:
        config: Configuration from YAML file
        year: Year for METS file
    """

    url_base = config["url_base"]

    # Root element
    mets = mets_root(config)

    # Add MODS section
    dmdSec = etree.SubElement(mets, "{http://www.loc.gov/METS/}dmdSec", ID="dmd_01")
    mdWrap = etree.SubElement(dmdSec, "{http://www.loc.gov/METS/}mdWrap", MDTYPE="MODS")
    xmlData = etree.SubElement(mdWrap, "{http://www.loc.gov/METS/}xmlData")
    mods = etree.SubElement(xmlData, "{http://www.loc.gov/mods/v3}mods")

    # Origin info
    origin_info = mods_originInfo(config)
    mods.append(origin_info)
    # OAI-PMH needs dateIssued for dc:date.
    etree.SubElement(
        origin_info,
        "{http://www.loc.gov/mods/v3}dateIssued",
        encoding="iso8601",
    ).text = f"{year}"

    """
    related_item = etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}relatedItem", type="host"
    )
    titleInfo = etree.SubElement(related_item, "{http://www.loc.gov/mods/v3}titleInfo")
    etree.SubElement(titleInfo, "{http://www.loc.gov/mods/v3}title").text = config[
        "title"
    ]
    record_info = etree.SubElement(
        related_item, "{http://www.loc.gov/mods/v3}recordInfo"
    )
    etree.SubElement(
        record_info,
        "{http://www.loc.gov/mods/v3}recordIdentifier",
        source="zdb",
    ).text = config["zdb_id"]
    etree.SubElement(
        related_item, "{http://www.loc.gov/mods/v3}identifier", type="zdb"
    ).text = config["zdb_id"]
    related_item_original = etree.SubElement(
        related_item,
        "{http://www.loc.gov/mods/v3}relatedItem",
        type="original",
    )
    etree.SubElement(
        related_item_original,
        "{http://www.loc.gov/mods/v3}identifier",
        type="zdb",
    ).text = config["zdb_original"]
    """

    # Kitodo uses classification for collections.
    for collection in config["collections"]:
        etree.SubElement(
            mods,
            "{http://www.loc.gov/mods/v3}classification",
            authority=collection["authority"],
        ).text = collection["classification"]

    mods.append(mods_name(config))

    """
    etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}identifier", type="urn"
    ).text = config["urn"]
    etree.SubElement(mods, "{http://www.loc.gov/mods/v3}part", order=f"{year}")
    """

    # Administrative Metadaten
    mets.append(mets_amdSec(config))

    # Resource type
    type_of_resource = etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}typeOfResource"
    )
    type_of_resource.text = "text"

    # Genre
    genre = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}genre")
    genre.text = "newspaper"

    # Title info. Kitodo uses title, partNumber and partName.
    titleInfo = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}titleInfo")
    title = f'{config["title"]} {year}'
    etree.SubElement(titleInfo, "{http://www.loc.gov/mods/v3}title").text = title
    """
    etree.SubElement(titleInfo, "{http://www.loc.gov/mods/v3}title").text = config[
        "title"
    ]
    # etree.SubElement(titleInfo, "{http://www.loc.gov/mods/v3}subTitle").text = 'Untertitel'
    etree.SubElement(titleInfo, "{http://www.loc.gov/mods/v3}partNumber").text = (
        f"{year}"
    )
    # etree.SubElement(titleInfo, "{http://www.loc.gov/mods/v3}partName").text = 'Jahrgang'
    """

    # Kitodo uses recordIdentifier for OAI-PMH identifier.
    record_info = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}recordInfo")
    etree.SubElement(
        record_info,
        "{http://www.loc.gov/mods/v3}recordIdentifier",
        source="DE-ldb1",
    ).text = f'{config["identifier"]}-{year}'

    mods.append(mods_language(config))

    # Identifier
    """
    id_element = etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}identifier", type="local"
    )
    id_element.text = config["identifier"]
    """

    """
    related_item = etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}relatedItem", type="host"
    )
    etree.SubElement(
        related_item, "{http://www.loc.gov/mods/v3}identifier", type="zdb"
    ).text = config["zdb_id"]
    """

    # Required empty structMap
    structMap = etree.SubElement(
        mets, "{http://www.loc.gov/METS/}structMap", TYPE="LOGICAL"
    )
    id = 1
    div_newspaper = etree.SubElement(
        structMap,
        "{http://www.loc.gov/METS/}div",
        ID=f"log_{id:03d}",
        TYPE="newspaper",
        LABEL=config["title"],
    )
    etree.SubElement(
        div_newspaper,
        "{http://www.loc.gov/METS/}mptr",
        attrib={
            "LOCTYPE": "URL",
            "{http://www.w3.org/1999/xlink}href": f"{url_base}/mets.xml",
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
    for page in config["pages"]:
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
        days: set[int] = set()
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
                        issue_label: str = page["label"]
                        order = order + 1
                        name = f"{name}-{order}"
                        # print(f"{label=}")
                    div_day: XmlElement = etree.SubElement(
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
                            "{http://www.w3.org/1999/xlink}href": f"{url_base}/mets{name}.xml",
                        },
                    )

    xml = etree.tostring(mets, pretty_print=True, encoding="unicode")

    # Save to file
    dir_base = re.search(r"//[^/]+/(.*)", url_base).group(1)
    with open(f"{dir_base}/mets{year}.xml", "w", encoding="utf-8") as f:
        f.write(xml)


def create_newspaper_issue_mets(config: Any, page: Mapping[str, str], num_pages: int) -> None:
    """
    Create METS/MODS XML for newspaper issues
    """

    url_base = config["url_base"]
    issue_date = page["date"]
    dt = datetime.datetime.strptime(issue_date, "%Y-%m-%d")
    date_short = issue_date.replace("-", "")
    index = int(page["index"])
    year = issue_date[:4]
    dir = page["dir"]
    locale.setlocale(locale.LC_TIME, config["locale"])
    date_formatted = dt.strftime("%d. %B %Y")
    # date_short_formatted = dt.strftime("%x")

    # Root element
    mets = mets_root(config)

    # DMD Section with MODS
    dmdSec = etree.SubElement(mets, "{http://www.loc.gov/METS/}dmdSec", ID="dmd_0001")
    mdWrap = etree.SubElement(dmdSec, "{http://www.loc.gov/METS/}mdWrap", MDTYPE="MODS")
    xmlData = etree.SubElement(mdWrap, "{http://www.loc.gov/METS/}xmlData")
    mods = etree.SubElement(xmlData, "{http://www.loc.gov/mods/v3}mods")

    # Origin info
    origin_info = mods_originInfo(config)
    # OAI-PMH needs dateIssued for dc:date.
    etree.SubElement(
        origin_info,
        "{http://www.loc.gov/mods/v3}dateIssued",
        encoding="iso8601",
    ).text = issue_date
    mods.append(origin_info)

    # Add typeOfResource
    type_of_resource = etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}typeOfResource"
    )
    type_of_resource.text = "text"

    """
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
    etree.SubElement(origin_info, "{http://www.loc.gov/mods/v3}publisher").text = (
        config["publisher"]
    )
    """

    mods.append(mods_language(config))

    physicalDescription = etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}physicalDescription"
    )
    etree.SubElement(physicalDescription, "{http://www.loc.gov/mods/v3}extent").text = (
        f"{num_pages} Seiten"
    )

    related_item = etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}relatedItem", type="host"
    )
    record_info = etree.SubElement(
        related_item, "{http://www.loc.gov/mods/v3}recordInfo"
    )
    etree.SubElement(
        record_info,
        "{http://www.loc.gov/mods/v3}recordIdentifier",
        source="zdb",
    ).text = config["zdb_id"]
    etree.SubElement(
        related_item, "{http://www.loc.gov/mods/v3}identifier", type="zdb"
    ).text = config["zdb_id"]
    related_item_original = etree.SubElement(
        related_item,
        "{http://www.loc.gov/mods/v3}relatedItem",
        type="original",
    )
    etree.SubElement(
        related_item_original,
        "{http://www.loc.gov/mods/v3}identifier",
        type="zdb",
    ).text = config["zdb_original"]
    titleInfo = etree.SubElement(related_item, "{http://www.loc.gov/mods/v3}titleInfo")
    etree.SubElement(titleInfo, "{http://www.loc.gov/mods/v3}title").text = config[
        "title"
    ]

    # Kitodo uses classification for collections.
    collections: List[dict[str, str]] = config["collections"]
    for collection in collections:
        etree.SubElement(
            mods,
            "{http://www.loc.gov/mods/v3}classification",
            authority=collection["authority"],
        ).text = collection["classification"]

    mods.append(mods_name(config))

    # Identifier
    if "urn" in config:
        urn = urn_with_check_digit(f'{config["urn"]}-{date_short}-')
        id_element = etree.SubElement(
            mods, "{http://www.loc.gov/mods/v3}identifier", type="urn"
        )
        id_element.text = urn
        id_element = etree.SubElement(
            mods, "{http://www.loc.gov/mods/v3}identifier", type="purl"
        )
        id_element.text = f"https://digital.ladenburg.de/urn/{urn}"

    """
    id_element = etree.SubElement(
        mods, "{http://www.loc.gov/mods/v3}identifier", type="local"
    )
    etree.SubElement(
        id_element, "{http://www.loc.gov/mods/v3}identifier", type="zdb"
    ).text = config["zdb_id"]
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
    part = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}part", order=date_short)
    detail = etree.SubElement(part, "{http://www.loc.gov/mods/v3}detail", type="issue")
    number = etree.SubElement(detail, "{http://www.loc.gov/mods/v3}number")
    number.text = date_formatted

    # Kitodo uses recordIdentifier for OAI-PMH identifier.
    record_info = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}recordInfo")
    etree.SubElement(
        record_info,
        "{http://www.loc.gov/mods/v3}recordIdentifier",
        source="DE-ldb1",
    ).text = f'{config["identifier"]}-{date_short}'

    # Title info. Kitodo uses title, partNumber and partName.
    # Kitodo viewer shows "Titel: title partNumber partName".
    # Kitodo documents shows "title".
    titleInfo = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}titleInfo")
    title = f'{config["title"]} {issue_date}'
    etree.SubElement(titleInfo, "{http://www.loc.gov/mods/v3}title").text = title
    """
    etree.SubElement(titleInfo, "{http://www.loc.gov/mods/v3}partNumber").text = (
        issue_date
    )
    # etree.SubElement(titleInfo, "{http://www.loc.gov/mods/v3}partName").text = 'Ausgabe'
    """

    mets.append(mets_amdSec(config))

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
                "{http://www.w3.org/1999/xlink}href": f"{url_base}/{dir}/default/{dir}-{i + index - 1:03d}.jpg",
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
                "{http://www.w3.org/1999/xlink}href": f"{url_base}/{dir}/alto/{dir}-{i + index - 1:03d}.xml",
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
                "{http://www.w3.org/1999/xlink}href": f"{url_base}/{dir}/thumbs/{dir}-{i + index - 1:03d}.jpg",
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
        LABEL=config["title"],
    )
    etree.SubElement(
        div_newspaper,
        "{http://www.loc.gov/METS/}mptr",
        attrib={
            "LOCTYPE": "URL",
            "{http://www.w3.org/1999/xlink}href": f"{url_base}/mets.xml",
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
            "{http://www.w3.org/1999/xlink}href": f"{url_base}/mets{year}.xml",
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
        LABEL=date_formatted,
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

    # with open(f'{dir_base}/mets{year}.xml', 'w', encoding='utf-8') as f:
    #    f.write(xml)

    tree = etree.ElementTree(mets)

    # Write the tree to a file,
    # specifying the encoding and declaring XML version.
    dir_base = re.search(r"//[^/]+/(.*)", url_base).group(1)
    print(f"{dir_base}/mets{date_short}.xml")
    tree.write(
        f"{dir_base}/mets{date_short}.xml",
        pretty_print=True,
        encoding="UTF-8",
        xml_declaration=True,
    )

    return xml


def load_yaml_config(yaml_path: str):
    """Load YAML configuration file."""
    with open(yaml_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def create_mets(config: Any) -> None:
    pages = config["pages"]
    url_base = config["url_base"]
    dir_base = re.search(r"//[^/]+/(.*)", url_base).group(1)

    years: List[int] = []
    last_year = 0
    for i in range(len(pages)):
        page = pages[i]
        index = int(page["index"])
        next_index = 0
        if i + 1 < len(pages):
            next_index = int(pages[i + 1]["index"])
        num_pages = next_index - index
        if num_pages < 0:
            dir = page["dir"]
            num_pages = 0
            for next_index in range(index, 99999):
                filename = f"{dir_base}/{dir}/default/{dir}-{next_index:03d}.jpg"
                # ~ print(filename)
                num_pages = num_pages + 1
                if not os.path.exists(filename):
                    break
        # date = page["date"]
        # print(f"create_newspaper_mets {date} {num_pages}")
        create_newspaper_issue_mets(config, page, num_pages)
        year = int(page["date"][:4])
        if year != last_year:
            # print(f"create_newspaper_year_mets {year=}")
            create_newspaper_year_mets(config, year)
            years.append(year)
            last_year = year
    # print("create_newspaper_mets")
    create_newspaper_mets(config, years)


def main():
    if len(sys.argv) != 2:
        print("Usage: python script.py config.yaml")
        sys.exit(1)

    # Load config
    config = load_yaml_config(sys.argv[1])

    create_mets(config)


if __name__ == "__main__":
    main()
