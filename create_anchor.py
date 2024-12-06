#!/usr/bin/env python3

from lxml import etree

def create_newspaper_anchor_mets(title: str, publisher: str, identifier: str,
                               start_date: str, end_date: str = None) -> str:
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
        "xlink": "http://www.w3.org/1999/xlink"
    }
    
    mets = etree.Element("mets", nsmap=nsmap)
    
    # Add MODS section
    dmdSec = etree.SubElement(mets, "dmdSec", ID="DMD1")
    mdWrap = etree.SubElement(dmdSec, "mdWrap", MDTYPE="MODS")
    xmlData = etree.SubElement(mdWrap, "xmlData")
    mods = etree.SubElement(xmlData, "{http://www.loc.gov/mods/v3}mods")
    
    # Resource type
    type_of_resource = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}typeOfResource")
    type_of_resource.text = "text"
    
    # Genre
    genre = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}genre")
    genre.text = "newspaper"
    
    # Title info
    title_info = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}titleInfo")
    etree.SubElement(title_info, "{http://www.loc.gov/mods/v3}title").text = title
    
    # Origin info
    origin_info = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}originInfo")
    etree.SubElement(origin_info, "{http://www.loc.gov/mods/v3}publisher").text = publisher
    
    # Date range
    date_issued_start = etree.SubElement(origin_info, "{http://www.loc.gov/mods/v3}dateIssued", 
                                       encoding="iso8601", point="start")
    date_issued_start.text = start_date
    
    if end_date:
        date_issued_end = etree.SubElement(origin_info, "{http://www.loc.gov/mods/v3}dateIssued", 
                                         encoding="iso8601", point="end")
        date_issued_end.text = end_date
    
    # Identifier
    id_element = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}identifier", type="local")
    id_element.text = identifier
    
    # Language
    language = etree.SubElement(mods, "{http://www.loc.gov/mods/v3}language")
    language_term = etree.SubElement(language, "{http://www.loc.gov/mods/v3}languageTerm",
                                   type="code", authority="iso639-2b")
    language_term.text = "ger"  # Assuming German, adjust as needed
    
    # Required empty structMap
    structMap = etree.SubElement(mets, "structMap", TYPE="LOGICAL")
    div_newspaper = etree.SubElement(structMap, "div", TYPE="newspaper")
    
    return etree.tostring(mets, pretty_print=True, encoding='unicode')

# Example usage:
anchor_xml = create_newspaper_anchor_mets(
    title="Example Newspaper",
    publisher="Example Publisher",
    identifier="NEWS_ANCHOR",
    start_date="1900-01-01",
    end_date="1950-12-31"
)

# Save to file
with open('anchor.xml', 'w', encoding='utf-8') as f:
    f.write(anchor_xml)
