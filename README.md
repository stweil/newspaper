# Newspaper digitisation with METS/MODS

The script `create_mets.py` creates METS/MODS files for a digitised newspaper
from a single YAML file. It does not need a workflow system like
Kitodo.Production. The result is static files which can be shown with the
[DFG Viewer](https://dfg-viewer.de/).

## How it works

The script writes these files:

- `mets.xml` for the newspaper
- `metsYYYY.xml` for each year
- `metsYYYYMMDD.xml` for each issue, with links to images, full text and
  thumbnails

If there are more issues of the same day, their file names get the suffix `-2`,
`-3` and so on. Their names in the calendar get ` (2)`, ` (3)` and so on after
the date, if the YAML file gives no `label` for them.

The script writes a file only if it is new or if its content has changed. Such
a file gets the date and time of the run as `LASTMODDATE` in the METS header.
All other files are not touched and keep their old `LASTMODDATE`. The script
prints the names of the written files. To give a new date to all files, delete
the METS files and start the script again.

## Requirements

- Python 3.9 or newer
- Python packages: `pip install lxml PyYAML pypdf Pillow`
  (pypdf and Pillow are only needed for the PDF script)
- The locale from the YAML file, for example `de_DE.UTF-8`, must be installed.

## Sites

Each directory in `sites` has the files of one archive. It is the document
root of a website which needs only a web server for static files.

| Path | Content |
| --- | --- |
| `sites/ladenburg/index.html` | start page with links to the DFG Viewer |
| `sites/ladenburg/*.yaml` | one YAML file for each newspaper |
| `sites/ladenburg/data/` | directory index for the Apache web server, and the place for images, full text and METS files (these are not in the repository) |

`sites/ladenburg` is the website <https://digital.ladenburg.de/> with the
newspapers of the Stadtarchiv Ladenburg. To start a new site, copy this
directory and change the YAML files and the HTML files.

## Directory structure

All paths are relative to the directory in which the script is started. This
must be the directory of the archive, for example `sites/ladenburg`. The
path is taken from `url_base` without the host name. Example for
`url_base: https://example.org/data/Example_Newspaper`:

| Path | Content |
| --- | --- |
| `data/Example_Newspaper/1949/default/1949-001.jpg` | images |
| `data/Example_Newspaper/1949/alto/1949-001.xml` | full text (ALTO) |
| `data/Example_Newspaper/1949/thumbs/1949-001.jpg` | thumbnails |
| `data/Example_Newspaper/` | METS files |

## Usage

Start the scripts in the directory of the archive. The commands here are for a
directory like `sites/ladenburg`, where the scripts are two levels up.

1. Extract the page images from a PDF file. The target directory must exist.

   ```bash
   ../../pypdf_extract_images.py scan.pdf data/Example_Newspaper/1949/default/1949
   ```

2. Create the ALTO full text with an OCR program such as Tesseract, and the
   thumbnails, for example with ImageMagick.

3. Create the METS files.

   ```bash
   ../../create_mets.py Example_Newspaper.yaml
   ```

## YAML file

| Key | Meaning |
| --- | --- |
| `title`, `place`, `publisher` | printed newspaper |
| `start_date`, `end_date` | first and last date of the newspaper (`end_date` is optional) |
| `collections` | list of entries with `authority` and `classification` |
| `publisher_digital`, `editor_digital` | publisher and editor of the digital edition (optional) |
| `owner`, `owner_logo`, `owner_site_url`, `owner_contact` | shown by the DFG Viewer |
| `license` | web address of the licence for the digital copies |
| `license_name` | name of the licence, needed if it is not the Public Domain Mark |
| `access_status` | `open access` (default), `embargoed access`, `restricted access` or `metadata only access` |
| `identifier`, `record_source` | local record identifier and its source (the source is optional) |
| `zdb_id`, `zdb_original` | ZDB numbers of the digital and the printed edition |
| `zdb_url` | web address of the catalogue record, shown by the DFG Viewer |
| `urn`, `urn_url` | base for URNs and address of a URN resolver (optional) |
| `sru_url` | address of an SRU interface (optional) |
| `createdate` | creation date for the METS header (optional, without it the files get no header) |
| `url_base` | public address of the newspaper directory |
| `locale` | locale for the names of months |
| `image_offset` | `0` (default) if the first image is number 001, `1` if it is 000 |
| `pages` | list of issues, see below |

Each issue has one entry in `pages`:

```yaml
pages: [
  {dir: "1949", date: "1949-07-02", index: 1},
  {dir: "1949", date: "1949-07-04", index: 7},
]
```

- `dir`: image directory
- `date`: date of the issue
- `index`: position of the first page in the image directory
- `label` (optional): replaces the date as the name of the issue

`comment` and `issue` are ignored.

## Licence

The scripts are free software under the GNU Affero General Public License,
version 3 or later, see [LICENSE](LICENSE). The licence of the digital copies is
given in each YAML file.
