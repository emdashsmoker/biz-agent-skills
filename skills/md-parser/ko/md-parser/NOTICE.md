# Notice

md-parser
Copyright (C) 2026 Em Dash Smoker

This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License along with this program in the file LICENSE. If not, see <https://www.gnu.org/licenses/>.

SPDX-License-Identifier: GPL-3.0-or-later

## Output exception

As an additional permission under section 7 of the GNU General Public License version 3, the copyright holder grants the following.

Files that this program produces when you run it, such as documents, slides, spreadsheets, charts, images, audio and data (the "Output"), are not covered by the GNU General Public License. This applies even when the Output contains text, templates, layouts, styles or other material taken from this program.

This permission covers the Output only. The program itself, including its instructions, references, scripts and templates, remains under GPL-3.0-or-later.

If you modify this program, you may extend this permission to your version, but you are not obligated to do so. If you do not wish to do so, delete this permission from your version.

## Third-party software

Packages, programs, fonts and models that this program installs or downloads at run time are not part of this program. They keep their own licenses.

This program does not bundle any item below. It installs, downloads or calls them at run time, or uses them when they are already installed. Their own dependencies are not listed. Fonts that ship with the operating system follow the operating system's license.

| Item | License | Use |
|---|---|---|
| markitdown | MIT | Required |
| pdfplumber | MIT | Required |
| python-hwpx | Apache-2.0 | Required |
| python-hwpx-automation | Apache-2.0 | Required |
| httpx | BSD-3-Clause | Required |
| trafilatura | Apache-2.0 | Required |
| beautifulsoup4 | MIT | Required |
| lxml | BSD-3-Clause | Required |
| rhwp | MIT | Downloaded for HWP input and for HWP to HWPX and PDF conversion |
| faster-whisper | MIT | Optional, for audio and video |
| Whisper models (Systran faster-whisper) | MIT | Downloaded on first transcription |
| PyAV | BSD-3-Clause | Optional, required by faster-whisper |
| pyhwp | AGPL-3.0-or-later | Optional, run as a separate process |
| six | MIT | Optional, required by pyhwp |
| FFmpeg | LGPL-2.1-or-later (GPL-2.0-or-later for some builds) | Optional |
| ExifTool | Artistic-1.0-Perl or GPL-1.0-or-later | Optional |

## HWP format notice

본 제품은 한컴의 HWP 문서 파일(.hwp) 공개 문서를 참고하여 개발하였습니다.

(This product was developed with reference to the HWP document file (.hwp) specification published by Hancom.)
