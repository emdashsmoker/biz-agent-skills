# Notice

paper-trail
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

This permission does not grant any right in third-party material that the program collects, such as documents, web pages, images and metadata. That material remains under the rights and terms of its owners.

## Third-party software

Packages, programs, fonts and models that this program installs or downloads at run time are not part of this program. They keep their own licenses.

This program does not bundle any item below. It installs, downloads or calls them at run time, or uses them when they are already installed. Their own dependencies are not listed. Fonts that ship with the operating system follow the operating system's license.

| Item | License | Use |
|---|---|---|
| ddgs | MIT | Required, web, news, image and video search |
| primp | MIT | Required by ddgs |
| httpx | BSD-3-Clause | Required, page and file retrieval |
| trafilatura | Apache-2.0 | Required, main text extraction from web pages |
| markitdown | MIT | Optional, text extraction from PDF and Office files |
| python-hwpx | Apache-2.0 | Optional, text extraction from HWPX files |
| pyhwp | AGPL-3.0-or-later | Optional, text extraction from HWP files, run as a separate process |
| six | MIT | Optional, required by pyhwp |

## Intended use

paper-trail is intended for collecting literature for education and research. It is not intended for continuous scraping services, resale of search results, bulk marketing, bulk data collection for model development, or similar work. The skill instructs the AI model to decline such requests.

This statement describes the purpose of the program. It is not an additional term of the GNU General Public License, which governs your rights to use, modify and redistribute the program.

## Third-party services

This program sends automated requests to third-party services: search engines through the ddgs library, a scholarly metadata API, and the websites that appear in search results. The terms of these services may restrict automated access, differ by service and change over time.

By default the program identifies itself in each request, follows robots.txt, waits between requests, and leaves the engines in its exclusion list out of fallback searches. These defaults reduce the load on third-party services. Whether a particular use complies with a service's terms depends on those terms and on how you use the program.

You are responsible for complying with the terms of the services you access, with applicable law, and with the rights and license terms of any material you collect. Documents, web pages and images that you collect remain the property of their rights holders.

Names of search services, websites and products mentioned in this program belong to their owners. This program is not affiliated with or endorsed by them.

## HWP format notice

본 제품은 한컴의 HWP 문서 파일(.hwp) 공개 문서를 참고하여 개발하였습니다.

(This product was developed with reference to the HWP document file (.hwp) specification published by Hancom.)
