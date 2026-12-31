---
name: md-parser
description: "Converts PDF, Hangul word processor (HWP, HWPX), Word (DOCX), PowerPoint (PPTX), Excel (XLSX, XLS), HTML, CSV, JSON, XML, EPUB, Outlook mail (MSG), Jupyter notebook (IPYNB), ZIP, image, web page address, caption (SRT, VTT), audio, and video files to Markdown (.md). It also converts HWP to HWPX and converts HWP or HWPX to PDF. Always use this skill when the user asks to \"convert to markdown\", \"turn this into md\", \"parse this\", \"extract the text\", \"pull out the file contents\", \"read this document\", \"extract the body of this web page\", \"hwp to hwpx\", \"hwp to pdf\", and so on, or when the content of an attached file or a web address must come out as Markdown. Also use it as a preprocessing step that turns material into text before follow-up work such as summarizing, analyzing, or translating."
license: GPL-3.0-or-later with an output exception. Terms in LICENSE and NOTICE.md
---

# md-parser

> This skill was translated from the Korean original. It may behave differently from what the original intends.

This skill converts documents, web pages, captions, audio, and video to Markdown files. `scripts/parse.py` does the conversion. The script runs a fixed sequence of engines for each input type. If an engine fails or returns an empty result, the script moves on to the next engine. All paths below are relative to the skill folder.

## Installation

Install only the packages that the input types need. Install before converting.

| Input type | Packages |
|---|---|
| Web address | httpx, trafilatura |
| PDF, office documents, and so on | `markitdown[pdf,docx,pptx,xlsx,xls,outlook]`, pdfplumber |
| HWPX | `python-hwpx>=7.3.1,<8`, `python-hwpx-automation>=8.3.1,<9`, beautifulsoup4, lxml |
| HWP | The HWPX packages, pyhwp, six, the rhwp executable |
| Audio, video | faster-whisper, `av<19` |
| Captions | none |

```bash
python -m pip install httpx trafilatura "markitdown[pdf,docx,pptx,xlsx,xls,outlook]" pdfplumber "python-hwpx>=7.3.1,<8" "python-hwpx-automation>=8.3.1,<9" beautifulsoup4 lxml
python -m pip install --use-pep517 pyhwp six
python -m pip install faster-whisper "av<19"
```

- Before installing, check the version and operation of the packages and programs that the execution environment already has. Use an install that meets the conditions of the commands above (version range and so on) as it is and skip installing it.
- In an environment that persists after the session (a personal desktop, a container environment that stays in use while a service is maintained, and so on), leave an existing install that does not meet the conditions as it is and install the required version in an isolated environment for the work (a virtual environment, a conda environment, and so on). Replacing the existing version can break other work that depends on it.
- Install new packages into an isolated environment for the work (a virtual environment, a conda environment, and so on). In a disposable execution environment that is discarded when the session ends, install directly in whatever way that environment allows. An install that changes the whole execution environment, such as an option that turns off the package protection of the system Python, the operating system package manager, or administrator rights, runs directly only in a disposable execution environment. In an environment that persists after the session, present what will be installed and the commands to the user and run them after the user allows it.
- pyhwp is published as source only. `--use-pep517` avoids a build error that occurs with the setuptools shipped by some Linux distributions. If the install fails with a build error about `install_layout`, set the environment variable `SETUPTOOLS_USE_DISTUTILS` to `stdlib` and install again. If that also fails, continue without pyhwp. HWP files that python-hwpx and rhwp cannot convert then end with the `failed` error.
- pyhwp needs six to run but does not install six as a dependency. The install command therefore includes six.
- Install python-hwpx and python-hwpx-automation within the ranges in the command above. Both packages remove public names only at a major boundary, and the script was verified with the lower bounds (python-hwpx 7.3.1, python-hwpx-automation 8.3.1). If an installed version is outside the range, the script prints a `[WARN]` line with the install command and converts with the next path.
- If HWPX or HWP conversion moves on to the next path because of a python-hwpx error while the installed versions are inside the range, install the lower bounds with `python -m pip install "python-hwpx==7.3.1" "python-hwpx-automation==8.3.1"` and run again. In an environment that persists after the session, change the version of a package that was already there only inside an isolated environment. If the second run also fails, fix only the failing call and record the fix in the final report.
- If the output shows DeprecationWarning lines, continue the work and quote that text unchanged in the final report.
- The decoder bundled with faster-whisper 1.2.1 uses an argument that PyAV 19 removed. The install command therefore pins `av<19`. If an error about `metadata_errors` appears in an environment without ffmpeg, reinstall PyAV with the `av<19` condition and run the script again.
- Whisper models are downloaded from Hugging Face on the first transcription. The download needs network access. If the environment restricts network access, tell the user that the model cannot be downloaded.
- If ffmpeg is installed, it decodes the audio first. Without it, the decoder bundled with faster-whisper is used. Image metadata needs exiftool. Other formats convert normally without exiftool.

### Obtaining rhwp

If the input includes HWP files, obtain the rhwp (https://github.com/edwardkim/rhwp) executable during package installation. rhwp converts HWP files that python-hwpx cannot read, such as distribution documents, to HWPX. The script then writes the tables of that HWPX as Markdown tables. Obtaining rhwp after conversion has started means running the conversion again, so finish obtaining it before conversion.

- The script looks for rhwp on PATH, in `~/.local/bin`, and in the cargo install folder (default `~/.cargo/bin`), in that order. If rhwp is in one of these three places, run the executable found with the `--version` option to confirm that it works, and skip obtaining it. Use a working existing executable as it is whatever its version. If conversion fails with the existing executable and another version is needed, obtain the latest stable version. In an environment that persists after the session, leave the existing file as it is, put the new executable in a separate folder, and add that folder to the front of PATH.
- If rhwp is missing, obtain the latest stable version by the principles below. Commands, addresses, and file names are not fixed to the values of one version, so check them in the official guidance at the time of obtaining.
    - (Origin) Use the official rhwp repository and the distribution routes that repository points to. Other packages with the same or a similar name (packages meant as a library or an editor, and so on) are not a source of the executable.
    - (Distribution check) Check the latest stable version and the distribution method at that time in the guidance documents, releases, package registry entries, and so on of the official repository. Use whatever the environment can reach for this (web pages, the repository API, the git protocol, and so on).
    - (Example addresses and commands) The addresses to reach are written out so that the user and the security check of the execution environment can review the access targets in advance. Examples are the checksum file of the latest release `https://github.com/edwardkim/rhwp/releases/latest/download/SHA256SUMS.txt`, an asset of the latest release `https://github.com/edwardkim/rhwp/releases/latest/download/<file name>`, an asset of a given tag `https://github.com/edwardkim/rhwp/releases/download/<tag>/<file name>`, the tag lookup `git ls-remote --tags --refs https://github.com/edwardkim/rhwp`, the raw guidance document `https://raw.githubusercontent.com/edwardkim/rhwp/<tag>/README.md`, the release page `https://github.com/edwardkim/rhwp/releases/latest`, the repository API `https://api.github.com/repos/edwardkim/rhwp/releases/tags/<tag>`, the host that asset addresses redirect to `release-assets.githubusercontent.com`, and so on. The examples are the values at the time of writing. Where the official guidance differs, follow the official guidance.
    - (Route order) Try downloading the prebuilt executable of the official release for the current platform (operating system, CPU) first. When that route fails, go on to installing with a package manager (cargo and so on) and then to building from source, in that order. A prebuilt executable is obtained without compiling and has the features of the official build configuration. When a route fails, find the cause and actually try the next route in the order.
    - (Direct asset download) Download the prebuilt executable directly from the release asset addresses. Download the checksum file first, read the asset file name for the current platform from it, download that asset, then compare the checksum. An asset address redirects to the release file storage host of GitHub, so use the redirect-following option of the download tool.
    - (When the prebuilt executable route counts as failed) Make the attempts below in order and stop at the attempt that obtains the executable. Count this route as failed when every attempt has failed. A refused release page or repository API is the failure of one access method. Make every attempt with the network settings of the execution environment left as they are, against the addresses of the official rhwp repository and the GitHub hosts those addresses redirect to. Record the requested address and the response (status code, error text, and so on) of each attempt, and write the record in the failure reason of the final report.
        1. Download the checksum file and the asset from the latest release addresses.
        2. Look up the latest stable version tag over the git protocol and download the checksum file and the asset from the addresses of that tag.
        3. If the release of the latest stable version has no asset for the current platform, download the checksum file and the asset from the addresses of the previous stable version tag.
    - (Integrity) If the distributor publishes checksums or signatures (`SHA256SUMS.txt` in a release and so on), compare them with the downloaded file. If no value to compare is found, first try a route that verifies what it downloads (a package manager install and so on). If that route is not available either, ask the user whether to use the executable obtained without verification.
    - (Placement) Place the executable in `~/.local/bin` under the name rhwp (rhwp.exe on Windows). The scripts look for rhwp at this location and under this name. Run the placed executable with the `--version` option to confirm that it works.
    - (cargo install) This is the route for when the prebuilt executable route has failed. If cargo is present and the installed Rust is at least the rust-version value of `cargo info rhwp`, install the executable with `cargo install rhwp --locked --bin rhwp`. The executable goes to the cargo install folder (default `~/.cargo/bin`), where the scripts look for rhwp. The command and options are the values at the time of writing. Where the official guidance differs, follow the official guidance.
    - (Build profile) On a route that needs compiling, build with the command of the official guidance and the default profile. If the user asks for a fast build, look up the profile definitions in the package manifest (Cargo.toml and so on). If it defines a profile that builds faster (one that reduces link-time optimization or raises parallel code generation, and so on), choose that profile and state the profile used in the final report. If it defines none, build with the default profile and tell the user. If an executable built with the chosen profile shows a problem, build again with the default profile.
    - (Routes that need compiling) A source install by a package manager and a source build take longer than downloading an executable. If the environment limits command run time, use its background execution feature.
- If the permission check of the environment refuses a command that downloads or runs rhwp, stop obtaining it and ask the user whether rhwp may be downloaded and run.
- If rhwp cannot be obtained, tell the user and continue the conversion. HWP files that python-hwpx cannot read are converted with pyhwp, which leaves out the content of tables and figures.
- The scripts make the HWPX file by running rhwp with the command in the `RHWP_HWPX_COMMAND` value. If the rhwp error text in the conversion log says that a command or option is unknown (`알 수 없는 명령`, `unknown command`, and so on), find the command with the same function in `rhwp --help`. Change the `RHWP_HWPX_COMMAND` value or the rhwp call in the script to match that command, then run the conversion again. Record the change in the final report.

## Input conversion

### Processing by input type

| Input | Extensions | Processing order | Result |
|---|---|---|---|
| Web page | http, https address | trafilatura body extraction, simple HTML extraction on failure | Headings, lists, and tables of the body come out as Markdown syntax. Pages behind a login or subscription yield only their public part |
| File at a web address | An address that ends in an extension below or answers in that format | Downloaded, then processed in the same order as a local file of that extension | Same as the result for that file type |
| PDF | .pdf | markitdown, pdfplumber for the table file | Table layout can break in the body text, so check tables in the `tables_path` file. pdfplumber splits cells along ruled lines, so tables without lines can come out with misaligned cells |
| HWPX | .hwpx | python-hwpx-automation to_markdown, python-hwpx TextExtractor, direct reading of section XML | Tables come out as Markdown tables. The to_markdown result can miss text inside shapes, so for documents with shapes the full text goes to the `fulltext_path` file. If the chain falls back to TextExtractor, tables come out as paragraph text. If it falls back to direct XML reading, tables are collected after the body text |
| HWP | .hwp | python-hwpx-automation to_markdown, rhwp conversion to HWPX followed by the HWPX order, pyhwp hwp5txt | The first two paths write tables as Markdown tables. python-hwpx cannot read distribution documents, so the rhwp path converts them. The rhwp path runs only when the rhwp executable is present. hwp5txt replaces tables and shapes with `<표>` (table) and `<그림>` (picture) and omits their content |
| Other documents | .docx .pptx .xlsx .xls .csv .html .htm .epub .ipynb .msg .rss .atom .txt .md .json .jsonl .xml .zip | markitdown | Headings, lists, tables, and links become Markdown syntax. Text files are copied as-is apart from whitespace cleanup. ZIP files have each contained file converted one by one |
| Images | .jpg .jpeg .png | markitdown | With exiftool installed, EXIF metadata comes out |
| Captions | .srt .vtt | Removes timing lines, markup tags, and consecutive duplicate lines | Caption sentences remain, one paragraph per cue |
| Audio and video | .ogg .opus .m4a .aac .mp3 .wav .flac .wma .webm .amr .mp4 .mkv .avi .mov | faster-whisper | Transcribed on the user's machine, one paragraph per transcript segment |

- For legacy Word (.doc), legacy PowerPoint (.ppt), .gif, or .webp, ask the user for a copy saved as .docx, .pptx, or .png.
- When the execution environment can read images, the model reads the text of images and scanned PDFs directly from the image or the page and writes it out.
- Hancom specification notice: "본 제품은 한컴의 HWP 문서 파일(.hwp) 공개 문서를 참고하여 개발하였습니다." (This product was developed with reference to the HWP document file (.hwp) specification published by Hancom.)

### Script usage

Run the script once per input. Output files are saved in the `--out-dir` folder, which defaults to the subfolder `parsed` of the current folder. If an output file with the same name already exists, the new file is saved with a number added to the end of its name.

```bash
python scripts/parse.py <input file or web address> --out-dir <output folder>
python scripts/parse.py <input file> --out-dir <output folder> --chunk --chunk-size 2000
python scripts/parse.py <audio or video file> --probe
python scripts/parse.py <audio or video file> --out-dir <output folder> --model small --language en
python scripts/parse.py <caption file> --out-dir <output folder> --start 00:10:00 --end 00:25:00
```

| Option | Default | Purpose |
|---|---|---|
| `--out-dir` | `parsed` | Output folder |
| `--chunk`, `--chunk-size` | off, 2000 | Creates chunk files split at heading and paragraph boundaries |
| `--timeout` | 15 | Web request timeout in seconds |
| `--start`, `--end` | whole input | Processing range for captions and audio (e.g. 00:10:00) |
| `--timestamps` | off | Prefixes caption and transcript segments with a time |
| `--probe` | off | Estimates the transcription time of each model on this machine from a sample transcription |
| `--model` | tiny | Whisper model size |
| `--language` | detected automatically | Audio language code (e.g. ko, en) |
| `--beam-size` | 5 | Beam search size |

- Use `--chunk` when the user asks for chunks or splitting. The target size is 2,000 characters unless the user sets one.
- Chunks are split at headings (#) first. Pieces larger than 1.5 times the target size are split again at paragraph boundaries.

### Reading the result

The script prints a JSON summary of the result. The body is the file in `output_path`, or the files in `chunk_paths` with `--chunk`. If the summary has one of the paths below, use that file as well.

| Key | Created when | Content |
|---|---|---|
| `tables_path` | A PDF contains detected tables | Tables extracted by pdfplumber |
| `fulltext_path` | An HWPX file has text inside shapes such as text boxes | Full text including text inside tables and shapes. Table layout is not kept |

Every output file starts with a YAML header. The basic fields are the source (source), the extension (format), the engine used (engine), the conversion time (parsed_at), and the character count (char_count). The results below add fields.

| Result | Added fields |
|---|---|
| Chunk files | chunk number (chunk), total number of chunks (total_chunks) |
| Web pages | title (title), author (author), publication date (date), site (site) |
| Captions | number of cues (cue_count) |
| Audio and video | full length (duration), detected language (language), language detection probability (language_probability), transcription model (model), decoder (decoder) |

The to_markdown result for HWPX and HWP escapes body characters that overlap with Markdown syntax (`R&amp;D`, `3\~5`, `\- item`, `&lt;Table 1&gt;` and so on). A Markdown viewer shows the original characters. When reading or quoting the result, read each escape as the original character and write the original character.

Handle the `warnings` and `error` values of the summary with the table below.

| Value | Meaning | Response |
|---|---|---|
| `missing_dependency` | A package is missing | Install the packages with the `install` command in the result, then run the script again |
| `encrypted` | Password-protected file | Ask for a copy with the password removed |
| `zip_media` | The ZIP contains audio or video files | Extract the archive, run the script on each file, and use the output files together. Where a speech recognition package is installed, markitdown sends audio inside a ZIP to an external speech recognition service |
| `text_empty` | The result has almost no text | Documents and images are likely scans. When the environment can read images, read the pages or images directly and write out the text. In an environment that cannot read images, tell the user that a text recognition (OCR) tool is needed. For audio and captions, the range likely has no speech or the file has no audio track, so ask the user to check the `--start` and `--end` values and the source file |
| `hwpx_table_fallback` | to_markdown failed and another path converted the file. Tables may not come out as Markdown tables | If the error text in the `[WARN]` line contains an install command, run it and convert again. If converting again is not possible, tell the user which engine was used and how the table quality differs |
| `hwp_table_placeholder` | Converted with pyhwp (hwp5txt). The content of tables and figures is replaced by `<표>` and `<그림>` | If the to_markdown error text in the log contains an install command, run it and convert again. If the log shows `rhwp executable not found`, rerun the steps in "Obtaining rhwp" and convert again. If tables still do not come out, ask for a copy saved as HWPX in the Hangul word processor |
| `unsupported_extract` | A format with no text extraction | Ask for a copy saved in a format from the "Processing by input type" table |
| `unsupported_content_type` | The web address answers in a format outside web pages and supported files | Tell the user that the content of the address cannot be read |
| `failed` | The request or conversion failed (see `status_code` and `detail`) | Tell the user the cause in `detail` and ask for another address or the file |

If the log shows a `switching to the next engine` line, compare the `engine` of the summary with the result column of the "Processing by input type" table and tell the user about any quality difference.

### Web addresses

- Fetch with the script first. If network limits in the environment keep the script from reaching the address, use the web reading tool the environment provides. If there is none, ask the user for the file or the text.
- The skill has no search function. Addresses come from the user or from separate web search results.
- Pages behind a login or subscription yield only their publicly visible content. If the body is missing, ask the user to supply it.

### Audio and video

Audio and video files are transcribed with the Whisper models published by OpenAI. The script decodes the file to 16 kHz mono and transcribes it in int8 on the CPU of the user's machine. The audio therefore stays on the user's machine.

- If the user asks for times, add `--timestamps`. If the user asks for one part only, process that range with `--start` and `--end`.
- Once the audio language is known, set it with `--language`. Without `--language`, the script detects the language 30 seconds at a time from the start of the recording. A long silence at the start can lead to a wrong language.
- Choose the transcription model by following the "Choosing the transcription model" section.

### Choosing the transcription model

Whisper comes in several model sizes. Larger models recognize speech more accurately and take more time and memory. The same model can take very different times on different machines. Measure the processing speed on the machine that will transcribe first. The user then compares time and accuracy from the measurement and chooses a model. If the user named a model in the request, skip the steps below and transcribe with that model.

1. Run a probe with `--probe`. Give `--start`, `--end`, `--language`, and `--beam-size` the same values as the real transcription. The script transcribes 60 seconds from the middle of the range with tiny to measure the speed. The expected time range per model, calculated from the measurement, is written to `estimates`.
2. Pick a recommended model with the criteria below.
    - First set the accuracy the result needs. A reader who uses the transcript as it is needs high accuracy. Use that corrects misrecognized words from the surrounding sentences, such as summarizing or analyzing, needs only lower accuracy.
    - Judge how hard the recording is to recognize from confirmed facts. Confirmed facts are the recording conditions the user stated (noise, number of speakers, share of technical terms) and the language detection result of the probe (`language`, `language_probability`).
    - Recommend the model with the shortest expected time among the models that meet the required accuracy and the recognition difficulty. Move up to a larger model one step at a time, only when confirmed facts call for it.
    - If the expected time of the recommended model is long, also offer the next smaller model as an alternative.
3. Explain to the user in this order: what a transcription model is, the machine specs (`cpu_count`, `memory_gb`), the length of the processing range (`target_duration`), a table of expected times per model, and the recommended model with the reason. Explain the transcription model in two or three sentences. Cover the role of the model, the change with model size (accuracy, transcription time, memory use), the download of a model used for the first time, and the processing of the audio on the user's machine. Skip the explanation if the user says they already know transcription models. Present the expected times as a table with the columns model, expected time, and recognition accuracy. Write each expected time as the `min`-`max` range from `estimates`.
4. Ask the user to choose a model. Start the transcription after the user chooses.
5. Transcribe with the chosen model set in `--model`. If the probe's `language_probability` is above 0.5, also set the probe's `language` with `--language`.

| Model | Parameters | Relative speed (vs large) | Peak memory (measured) | Recognition accuracy (relative grade) |
|---|---|---|---|---|
| tiny | about 39 million | about 10x | about 0.4 GB | lowest |
| base | about 74 million | about 7x | about 0.5 GB | low |
| small | about 244 million | about 4x | about 1.2 GB | medium |
| medium | about 769 million | about 2x | about 3.3 GB | high |
| large-v3 | about 1,550 million | 1x | about 5.5 GB | highest |

- The relative speeds were measured on GPU. Judge CPU transcription time from the `--probe` result.
- The accuracy grades are the relative order of the models. Actual recognition quality varies widely with the language and the recording conditions.
- The expected times cover transcription only. A model used for the first time adds its download time. The actual transcription time can exceed the estimate depending on the recording conditions.
- Remove models whose peak memory exceeds `memory_gb` from the choices. When presenting a model whose peak memory is close to `memory_gb`, also mention that it may fail for lack of memory. If `memory_gb` is null, say that the memory could not be checked.
- For several audio files, run a probe on each file. Calculate the total expected time per model with code and present it at once.
- If the environment limits command run time, compare the limit with the upper bound of the chosen model's expected time. If the upper bound is longer, transcribe with the environment's background execution feature. Without one, split the processing range with `--start` and `--end` into parts shorter than the limit and transcribe them one by one.

> OpenAI (2022), Parameters and relative speed per Whisper model size (https://github.com/openai/whisper)

> (Peak memory measurement conditions) faster-whisper 1.2.1, CPU int8, beam size 5, 250 seconds of Zeroth Korean test audio (https://huggingface.co/datasets/Bingsu/zeroth-korean)

### Caption files

- Clean caption files with the script. Auto-generated captions sometimes repeat one sentence across several cues, so the script drops a line identical to the line before it.
- When the user wants only a certain time span, extract that span with `--start` and `--end`.

### Video platform addresses

When the user provides only the address of a video page on a video sharing service, do not download the video or its captions with automated tools without the user's consent. Platform terms sometimes restrict automated collection and downloading. Ask the user for one of the following.

- A caption file (.srt, .vtt) the user obtained in a way the platform's terms allow
- Text copied from the platform's own transcript view
- An audio or video file the user holds

Explain how to obtain captions only when the user asks. Follow this order when explaining.

1. Identify the platform from the address the user provided.
2. Summarize the ways to obtain captions on that platform from the model's own knowledge. Consider both the platform's built-in features and outside methods.
3. If the environment provides a web search tool, check step 2 against current information. Platform features, terms, and whether outside methods still work change often. Without a search tool, tell the user the guidance may be out of date.
4. Guide the user through the most useful method in steps they can follow themselves. When choosing, put official and lawful routes first. Judge usefulness by whether it runs in the user's environment, whether it yields captions in the needed language, and how few steps it takes.
5. Explain the risks that come with the method thoroughly.
6. Ask the user whether to carry out the method. If the user wants it, carry it out in the current environment. If the environment cannot run it, guide the user to run it themselves. Either way, obtain caption files as .srt or .vtt.
7. Once the captions are obtained, convert that caption file and continue with the work the user first asked for.

### Environments that cannot run the script

If Python cannot run or the required packages cannot be installed, convert with the features that the execution environment provides.

- When the environment can read documents or images directly, the model reads the content in source order and writes headings, lists, and tables in Markdown syntax.
- For web addresses, follow the web reading tool route in "Web addresses".
- For audio and video, ask the user for a caption file or a transcript.
- When saving a conversion result to a file, add the same YAML header as the script output and write the method used in the `engine` field. In an environment that cannot save files, put the result in the chat reply.

## Delivering the result

- Set `--out-dir` to a folder from which the user can download the output files.
- If a `tables_path` or `fulltext_path` file exists, deliver it together with the body file and explain the purpose of each file in one line.
- In the chat reply, list the output files, the engine used, the character count, and any warnings with the response taken.

## HWP and HWPX file conversion

When the user asks to convert HWP to HWPX or to convert HWP or HWPX to PDF, convert with the rhwp (https://github.com/edwardkim/rhwp) commands. Markdown conversion does not need this section.

```bash
rhwp export-hwpx <input.hwp> <output.hwpx> --verify
rhwp export-pdf <input.hwp or input.hwpx> -o <output.pdf>
```

- If the commands above do not run, find the command with the same function in `rhwp --help` and use it.
- `--verify` reads the converted HWPX again and compares its content with the source. If differences are reported, tell the user about them.
- When the user asks for PNG mode (a PNG-based PDF) for the PDF conversion of an HWP or HWPX file, make the page PNGs with the page PNG output command of rhwp (named `export-png` at the time of writing) and build a PDF that holds those PNGs in page order, one per page. Build the PDF with an image tool that the execution environment has (Pillow and so on).
    - Whether an rhwp executable has the page PNG output feature depends on its build configuration. If the command fails because the feature is missing, obtain an executable that has the feature in the route order of "Obtaining rhwp".
    - On a route that needs compiling, build with the build feature option that the official guidance requires for page PNG output. The example at the time of writing is `cargo install rhwp --locked --bin rhwp --features native-skia`. Check the option name in the official guidance at the time of obtaining.
    - If no executable with the feature can be obtained, tell the user and convert with `export-pdf`.
- The PDF is drawn by rhwp after it lays out the document again. Line breaks, page boundaries, and fonts can differ from the PDF export of the Hangul word processor, and some formatting can look different from the source. When delivering the PDF, tell the user this, and advise them to save the PDF for submission from the Hangul word processor.
- Open the pages of the converted PDF as images and check that the text is visible. If the document fonts are missing from the environment, some pages can come out without text. In that case install the fonts or pass `--font-path <font folder>` and convert again.
- Obtain the rhwp executable with the steps in "Obtaining rhwp" before converting. If rhwp is not on PATH, run the commands with the full path of the location where it was found, such as `~/.local/bin/rhwp`.
- If rhwp cannot be obtained, tell the user and ask for a copy saved as HWPX or PDF in the Hangul word processor.
