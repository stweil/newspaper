#!/usr/bin/env python3

# SPDX-FileCopyrightText: 2024-2026 Stefan Weil
# SPDX-License-Identifier: AGPL-3.0-or-later

# Extrahiere Bilddaten aus PDF-Datei.
# Dabei wird das extrahierte Bild gedreht und beschnitten, damit es wie im PDF aussieht.
# Im Protokoll wird zusätzlich bei Seiten mit Bookmark der Titel ausgegeben.

# page={'/Contents': IndirectObject(915, 0, 4379330448), '/CropBox': [106.575, 195.911, 1180.17, 984.255], '/MediaBox': [0, 0, 1387, 994], '/Parent': IndirectObject(863, 0, 4379330448), '/Resources': {'/ProcSet': ['/PDF', '/ImageC'], '/XObject': {'/Im1': IndirectObject(916, 0, 4379330448)}}, '/Rotate': 90, '/Type': '/Page'}

import os
import subprocess
import sys

from PIL import Image, ImageDraw
import pypdf


def extract_images(pdf_file, image_root):
  ocr = True
  ocr = False
  verbose = True
  pdf_reader = pypdf.PdfReader(pdf_file)

  # Get the table of contents
  toc = pdf_reader.outline

  # Print the table of contents
  page_titels = {}
  page_references = set()
  for outline_item in pdf_reader.outline:
    page_titels[outline_item.page] = outline_item.title
    page_references.add(outline_item.page)

  for page_num, page in enumerate(pdf_reader.pages):
    page_num = page_num + 1
    if page.indirect_reference in page_references:
      print(f'page {page_num} - {page_titels[page.indirect_reference]}')
    else:
      print(f'page {page_num}')
    print(f'{page=}')
    print(f'{page.cropbox=}')
    print(f'{page.mediabox=}')
    print(f'{page.rotation=}')
    print(f'{page.images=}')

    assert page.mediabox.left == 0
    # assert page.mediabox.bottom == 0
    assert page.mediabox.right == page.mediabox[2]
    assert page.mediabox.top == page.mediabox[3]

    for count, image_file_object in enumerate(page.images):
      print(f'{count=}')
      # print(f'{image_file_object.name=}, {image_file_object.image=}')
      image = image_file_object.image
      width, height = image.size
      # print(f'{image.size=}')
      f = width / page.mediabox.right
      # print(f'{f=}')
      # f = height / page.mediabox.top
      # print(f'{f=}')
      left = page.cropbox.left * f
      top = height - page.cropbox.top * f
      right = page.cropbox.right * f
      bottom = height - page.cropbox.bottom * f
      # print(f'{(left, top, right, bottom)=}')
      ##  print(f'{image.info=}')
      image = image.crop((left, top, right, bottom))
      image = image.rotate(angle=-page.rotation, expand=True)
      # print(f'{image.info=}')
      extension = os.path.splitext(image_file_object.name)[1]
      if count == 0:
        imagename = f'{image_root}-{page_num:03d}{extension}'
      else:
        imagename = f'{image_root}-{page_num:03d}-{count:02d}{extension}'
      if verbose:
        print(f'write {imagename}')
      if extension == '.jpg':
        print(f'{image.info=}')
        image.save(imagename, dpi=(300, 300), progressive=False, optimize=True, quality=75)
        # imagename = f'{image_root}-{page_num:03d}.png'
        # image.save(imagename, dpi=(300, 300), optimize=True)
        # imagename = f'{image_root}-{page_num:03d}.jp2'
        # image.save(imagename, dpi=(300, 300), irreversible=True, quality_mode="rates", quality_layers=[50, 25])
        # image.save(imagename, quality=95)
      else:
        image.save(imagename)
      # imagename = f'{image_root}-{page_num:03d}{extension}'
      # with open(str(count) + image_file_object.name, "wb") as fp:
      #     fp.write(image_file_object.data)

      if ocr:
        model = 'ubma/frak2021_1.069'
        output = f'{image_root}-{page_num:03d}'
        command = [
          'tesseract',
          imagename,
          output,
          '-c', 'thresholding_method=1',
          '-l', model,
          '--psm', '1',
          'alto', 'txt'
        ]
        if verbose:
          print(f'run {command}')
        subprocess.run(command, check=True)

def list_toc(pdf_file):
    pdf_reader = pypdf.PdfReader(pdf_file)

    # Get the table of contents
    # Print the table of contents
    page_titels = {}
    page_references = set()
    for outline_item in pdf_reader.outline:
        # print(f'{outline_item.page}: {outline_item.title}')
        page_titels[outline_item.page] = outline_item.title
        page_references.add(outline_item.page)
    #   page_references.update(outline_item.page)

    for page_num, page in enumerate(pdf_reader.pages):
      page_num = page_num + 1
      if page.indirect_reference in page_references:
        print(f'{pdf_file} {page_num} - {page_titels[page.indirect_reference]}')
      else:
        print(f'{pdf_file} {page_num}')

def test(pdf_file):
    pdf_reader = pypdf.PdfReader(pdf_file)

    # Get the table of contents
    toc = pdf_reader.outline

    # Enumerate the pages, skipping any pages referenced in the table of contents
    toc_page_numbers = set()
    for outline_item in toc:
        # if hasattr(outline_item, '/Page'):
        # toc_page_numbers.add(outline_item.page + 1)
        #print(f'{outline_item.page.get_object()=}')
        print(f'{outline_item.page=}')
        print(f'{outline_item["/Page"]=}')

    for page_num, page in enumerate(pdf_reader.pages):
        if page_num + 1 not in toc_page_numbers:
            print(f"Page {page_num + 1}: {page.extract_text()[:50]}...")

    print(toc_page_numbers)

if __name__ == '__main__':
    if len(sys.argv) != 3:
        print(f'Usage: {sys.argv[0]} <PDF-file> <image-root>')
        sys.exit(1)

    if sys.argv[1] == 'list':
        pdf_file = sys.argv[2]
        list_toc(pdf_file)
    elif sys.argv[1] == 'test':
        pdf_file = sys.argv[2]
        test(pdf_file)
    else:
        pdf_file = sys.argv[1]
        image_root = sys.argv[2]
        extract_images(pdf_file, image_root)
