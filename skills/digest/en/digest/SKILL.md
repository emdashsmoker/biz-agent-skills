---
name: digest
description: Converts web addresses, documents (PDF, HWP, HWPX, DOCX, PPTX, XLSX and more), audio and video files, caption files (SRT, VTT), and pasted text into text, then organizes them into meeting minutes, briefings, reports, translations, or markdown conversions. Audio is transcribed locally with faster-whisper, web pages are extracted with trafilatura, and documents are converted with markitdown, pdfplumber, python-hwpx, rhwp, and pyhwp. Use this skill whenever the user asks to write up meeting minutes, clean up a transcript, organize a recording, convert speech to text, clean up captions, summarize a video, summarize or translate a news article, translate a column, extract the body of a web page, convert a document to markdown, extract file contents, or write a report or briefing that combines several sources. Also use it whenever the user provides a file or link and asks for a summary, write-up, or translation, even without naming a format.
license: GPL-3.0-or-later with an output exception. Terms in LICENSE and NOTICE.md
---

# digest

This English version was translated from the Korean original. It may behave differently from what the original intends.

The skill turns many kinds of input into text and then into writing a reader can use without further editing. `scripts/parse.py` handles conversion and the model handles the writing. Save the conversion result to a file first, then read that file and write. Reading the raw input directly lets noise such as timing lines, markup tags, repeated lines, and so on leak into the result.

## Terms

| Term | Meaning |
|---|---|
| Input | A file the user submitted, a web address, or text pasted into the chat |
| Conversion | A file that carries the input's content unchanged as markdown text |
| Translation | The whole input rendered in another language |
| Write-up | A restructured text built from the input. Meeting minutes, briefings, and reports are write-ups |
| User language | The language the user writes in during the conversation |

## Workflow

1. Check the input. If a request arrives without input, briefly list the input types and output types available and ask for the input. For a meeting-minutes request, also list the grouping options (speaker, topic, time). Ask for the meeting name, date and time, and attendees at the same time.
2. Choose the output type using the "Output types" section.
3. Install the required packages. If the input includes HWP files, also obtain rhwp with the steps in "Obtaining rhwp". Do this before any other work.
4. Convert every input except pasted text with the script. Transcribe audio and video with the model the user selects in the "Choosing the transcription model" section.
5. Read the conversion result files. Read the original files directly only in the cases that the "Input conversion" section sets.
6. Write in the format for the chosen output type.
7. Go through the "Pre-delivery check" section, then deliver. Output write-ups and translations as a chat reply, and save them as a markdown file when the user wants a file. Deliver conversions as files.

When input arrives with the request, skip the guidance and start from step 2. After the first use, keep handling new input in the same conversation this way until the user asks you to stop.

## Output types

If the user specifies a type, format, or length, follow it. Otherwise check the table from the top and select the first matching type.

| Order | Condition | Output |
|---|---|---|
| 1 | The user only asks for a format change, such as convert, extract, reformat as markdown, and so on | Conversion |
| 2 | The user asks for a translation | Translation |
| 3 | The user says the input is from a meeting, or the input records several participants discussing agenda items | Meeting minutes |
| 4 | There is one input | Briefing |
| 5 | There are two or more inputs | Report |

Handle a summary request as a write-up following rows 3 to 5. When the request sets a length, such as "summarize in three lines", the user's length takes priority over the default format of the chosen type.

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
- For document addresses, extract the text only. If the user asks to keep the originals or the task collects documents found through web search, add `--download` to keep the originals in the `downloads` folder of the output folder.
- Bundle three or more downloaded files with `python scripts/parse.py --bundle --out-dir <output folder>` before delivery, and deliver two or fewer one by one. Before starting a second collection task in the same conversation, run `--clean` on that output folder to delete the earlier files.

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

### Reading limits

Set a per-input character limit with `--max-chars` so the conversion results read in one task stay within the model's context window. The input count is the number of inputs read in one task. If the user sets a limit, use it. If `truncated` in the result summary is true, tell the user that the later part was left out.

| Inputs | Limit per input (for a 1M-token context window) |
|---|---|
| 1-2 | no limit |
| 3-5 | 100,000 characters |
| 6-10 | 50,000 characters |
| 11-20 | 25,000 characters |
| 21 or more | 15,000 characters |

- The table assumes a total reading budget of 500,000 characters.
- If the context window is smaller than 1M tokens, multiply the table's limits by (context window tokens ÷ 1,000,000). Replace "no limit" with (context window tokens × 0.5 ÷ input count).
- If the context window size is unknown, calculate with 200,000 tokens.
- Do the limit arithmetic in code.
- Conversions are delivered only as files, so the limit does not apply to them.

## Write-up principles

These principles apply to meeting minutes, briefings, and reports.

- Use only what the input contains. Do not add claims, judgments, figures, or plans that are not in the input.
- Write a statement that assigns work, responsibility, cost, schedule, and so on (an action item, a request for cooperation, naming a person in charge or a deadline, and so on) only when the input or the user's request or description confirms a basis for it, such as an agreement, a decision, an instruction, or an acceptance. The rule covers what is assigned to the user, to people or organizations in the input, and to third parties. A write-up reads as an official record, so a statement without a basis, even a single sentence, leads to new work and responsibility for the people concerned. Apply this rule to the next steps in meeting minutes, the takeaways in a briefing, the solutions in a report, and so on. Apply it also to indirect statements such as "Cooperation from related departments needed", "Inclusion needs checking", and so on.
- Name the owner of every action whose basis is confirmed, and when the owner is not confirmed, state so (for example "Vendor data check agreed (owner not confirmed)", and so on). An action without an owner can be read as the responsibility of someone who never agreed to it.
- Write a proposal, request, or opinion that has not reached an agreement or decision so that its status shows (for example "Pilot delay proposed", "Review of a budget increase requested", and so on).
- Correct recognition errors in transcripts, auto-generated captions, and auto-generated meeting transcripts. Targets are words misheard as similar-sounding words, wrong word spacing, repeated segments, and sentences that do not connect to their surroundings.
- Correct only when surrounding sentences or other mentions in the input narrow the right spelling down to one option. If they do not, keep the original spelling. Apply the same test to proper nouns and technical terms.
- Write write-ups in the user language, including when the input is in another language.
- Do arithmetic on figures in code.
- Write external material that the input names as its basis in the same sentence as the content it supports (for example "based on a 2025 Census Bureau survey", and so on).

## Meeting minutes

Group by speaker, topic, or time. If the user names no grouping, group by topic. For a recording, finish transcription, correct the transcript, and treat it as the meeting transcript. Convert recordings and caption files for time-based grouping with `--timestamps`.

Before you start writing, check whether the meeting name, date and time, and attendees appear in the transcript or the user's description. Ask the user about the unconfirmed fields in a single question. When asking for the meeting name, also suggest a name based on the main agenda. Leave out the line for any field the user asks to omit or does not know. When grouping by speaker or naming owners in the next steps, if the transcript labels speakers without names (for example "Speaker 1"), ask in the same question for each speaker's name. If the user prefers not to say, keep the transcript labels. If the owner of an action item settled in the meeting is not confirmed, ask for that owner in the same question as well.

```markdown
# Meeting overview
- (Meeting name) Name of the meeting
- (Purpose) Purpose the meeting addressed
- (Date and time) YYYY-MM-DD HH:MM-HH:MM
- (Attendees) Name, Name, Name

# Discussion
## Header (speaker name for speaker grouping, used for other groupings when a breakdown helps)
- (Level-1 label) Claim
    + Evidence for the claim
    + (Level-2 label, when the evidence needs structuring) Evidence for the claim

# Next steps
- (Owner) Action item
```

| Grouping | Header (##) | Level-1 label | Level-2 label | How to group |
|---|---|---|---|---|
| Speaker | Speaker name | Topic | Keyword | Write one `##` header per speaker. Put all of that speaker's claims under that header. Use the name the user gave or the transcript label in the header. When the speaker's remarks need a breakdown (for example by agenda item, topic, and so on), add `###` headers under the speaker header |
| Topic | As needed | Topic | Keyword | Group similar claims under one topic. Topics must not overlap, and no discussion may be left out |
| Time | As needed | Topic | Keyword | Follow the order in which the discussion happened. Without time data, follow the order of remarks. Do not group by speaker, so the order of discussion stays intact |

- Write the purpose from the transcript as one concise, clear simple sentence with a single subject and predicate.
- The default format for the date and time is `YYYY-MM-DD HH:MM-HH:MM` on a 24-hour clock (for example 2026-03-05 14:00-15:30). If the user's region writes dates and times differently, follow that convention (for example 03/05/2026 2:00-3:30 PM for a user in the United States). Use the user's local time zone for the times.
- Separate attendees with commas.
- In the next steps, write the action items that the meeting agreed on, decided, or instructed, and those that the owner took on. Include only action items whose owner is confirmed. Action items whose owner is still not confirmed after the question, and proposals and requests that have not reached an agreement or decision, go under the discussion heading with their status stated.
- Write three to five lines for the next steps. If there are fewer than three such action items, write only those. If there are none, leave out the next steps section.
- Write each next-step line as one sentence that states the owner's action item. Include the deadline, the deliverable's recipient, and the deliverable confirmed in the transcript or the user's description (for example "(Minsu Kim) Pilot rollout plan draft to be reported to the executives by November 20", "(Jiyoung Park) Vendor data check results to be shared with the security team by next Friday", and similar lines). Leave out a deadline, recipient, or deliverable that is not confirmed.
- Do not indent level-1 lines. Indent level-2 lines.
- Do not duplicate the information in a header (for example a speaker name, an agenda item, and so on) in the labels or sentences under it.
- Use a level-2 label in cases where the evidence needs structuring (for example, when the evidence falls into several categories, expresses a complex concept, and so on).
- Attach evidence from the transcript as level 2 under every level-1 claim.

## Briefing

Preserve the order in which a single input presents its content. Videos, audio, articles, and documents all use this format.

```markdown
# Overview
- (Title) Title of the input
- (Field name) Confirmed basic information

# Summary
Three to five lines

# Content
## Subtopic following the input's order
- Content

# Takeaways
Three to five lines
```

| Input | Overview fields |
|---|---|
| Video captions, video file | Title, publisher, publication date, length, view count, source address |
| Audio file | File name, length, detected language |
| Web article | Title, outlet, author, publication date, source address |
| Document | Title, issuer, issue date, source |

- Fill the overview only with fields confirmed by the conversion metadata or the user's description. Leave out unconfirmed fields entirely.
- Write the content in the order it appears in the input. Videos and audio follow time order. Cover every topic without omission, with no length limit.
- In takeaways, write the implications of the content and what the input leaves unconfirmed. Describe what is unconfirmed as the current state of the input (for example "No schedule for the security rule change in the next steps", and so on). Do not write forecasts or judgments the input does not support.

## Report

Combine two or more inputs around topics.

- Structure a report that shares a status or trend as why, what, how. Structure a report that asks for a solution or decision as situation, complication, question, answer.
- Name each heading so its title alone tells the reader what follows.
- When inputs disagree, write each input's position side by side with its source.
- Keep the figures that drive the conclusion to three or fewer. More figures make the reader's basis for judgment unclear.
- Use at most three tables, only where a summary helps, placed right after the claim they support. Do not place tables back to back.
- Cite sources so each sentence can be traced to its input. Write sources in a `>` block as "Organization or author(year), title(link)", and use a separate block for each source. When several sources carry the same information, cite one representative source only. Citing several sources for the same information lowers readability and adds to the reader's cognitive load. When a sentence is supported well enough whichever of the sources is cited, treat them as sources of the same information. Select the most reliable source (whether it is the original source, whether it has editing and verification, and so on) as the representative source, and among equally reliable sources select the one that covers the widest range of the cited content.

## Translation

Translate into the language the user names. Without one, translate into the user language. If the source is already in the user language and no target is named, ask for the target language. Choose one of the following modes by the nature of the text.

| Mode | For | Rules |
|---|---|---|
| General translation | Texts centered on conveying facts, such as news reports, official letters, manuals, papers, meeting minutes, and so on | Render the whole source without distortion or omission. Use markdown and bullets only where the source uses them |
| Essay translation | Texts centered on the author's argument, such as essays, columns, editorials, op-eds, and so on | Translate everything without summarizing. Write the body in the target language's polite register (for Korean, 존댓말). Use bullets only where the author intended structure. Put an overview and a summary of up to ten lines at the top, written without the polite register |

- Intended structure often appears where items are listed after a colon (:). Do not convert narrative paragraphs into bullets.
- A translation follows the source's style, so the "Writing style" section does not apply. It does apply to the overview and summary of an essay translation.

## Conversion

- Run the script without `--max-chars` and deliver the result files through the environment's file delivery method. In the chat reply, list only the files and their character counts.
- If the result summary has `tables_path` or `fulltext_path`, deliver that file together with the body file.
- When the user asks for chunks or splitting, use `--chunk`.

## Writing style

These rules apply to all write-ups and to the overview and summary of an essay translation. The rules were written for Korean. In other languages, apply the same principles as terse bullet phrasing in that language.

- Write in bullet style and end lines with noun phrases (for example "Budget cut agreed", "Further review needed", "Recovery expected in H2", and so on). Keep a formal written register, and do not use a polite or honorific register. Do not use a colloquial or informal tone in endings, word choice, or phrasing, including colloquial words and slang (for example "kinda", "pretty much", "a bunch of", and so on). Replace a phrasal verb that has a formal one-word equivalent with that word, such as reduce for cut down and identify for figure out.
- Write each sentence so that adding back the omitted words restores it to a natural, complete sentence with the same meaning. Make the predicate agree naturally with its subject, object, and adverbials. Match the tense of each predicate to the time of the event it describes. Give items at the same level the same grammatical form, and do the same for parts joined by "and" or "or".
- Prefer a direct statement or a noun phrase to a relative clause that modifies a noun. A relative clause adds one more subject-predicate relation to the sentence and puts the content to deliver in a modifier position. For example, write "Approval steps overlap" rather than "A structure in which approval steps overlap".
- Put one message in each sentence. If an actor, an object, or a method appears twice in one sentence, split the sentence.
- A number draws the reader's eye first in a sentence and carries a stronger message than qualitative wording, so one minor number can shift the direction of the message the output conveys. Before carrying a number from the input into the output, identify which part of the message it supports, and confirm that it fits the content of the whole output and that deleting it would weaken the message. Carry over only numbers that meet these conditions.
- Do not join sentences with connectors such as "and", "but", "while", and so on. Use commas only to list three or more items of the same kind.
- Put a label in parentheses before a sentence when needed (for example "(Sales division) Q2 marketing budget cut agreed"). Do not attach labels with a colon or hyphen. Name labels after their content, and do not use empty names such as "Explanation", "Evidence", and so on. Like a heading, a label is read before the body, so apply the same criteria to it, writing it in qualitative terms first and keeping numbers in it to a minimum.
- A label is a marker that lets the reader find and compare items before reading the sentences. When the items under one parent divide by one criterion (for example actor, period, option, and so on), label every item with its category name. On other items, attach a label only when it carries information that the heading and the sentence do not.
- Do not repeat the information in a label in its heading or its sentence. When the same label appears in several places, check whether the classification overlaps. Merge overlapping content into one place.
- Give each heading one topic. Do not combine two topics as in "A and B". Within one text, keep headings either all keyword style or all sentence style.
- Write headings, labels, and table titles as noun phrases or compact statements with no relative clause. For example, write "Market environment change" rather than "The market environment that is changing".
- Aim to keep commas and other symbols in a heading to a minimum. Use a symbol only when convention or grammar requires it (a parenthesized title that marks a level, a year in parentheses, or quotation marks). Write a heading in qualitative terms first and keep numbers in it to a minimum. A number in a heading carries a stronger message than qualitative wording, is read first and sets the direction of the text, so a number unrelated to the key message or a number announcement becomes noise. Judging conservatively, use a number when deleting it or replacing it with a qualitative expression would change what the heading refers to or weaken the key message (a number in an official name, a figure that carries the key message, etc.). For example, write "Demand survey results from 1,200 companies" as "Company demand survey results" or similar, and state the survey size in the body.
- State in a heading the higher concept or direction that covers all its sub-items, and avoid listing the sub-items. State the concept clearly enough that the reader does not ask "So what does it mean?" or "Why can you say that?".
- At the levels below a sentence-style heading, do not repeat the content of the heading. At the level directly below a keyword-style heading, do not use the keyword of the heading as the subject.
- One bullet holds one sentence, and content that needs two or more sentences is split into bullets at the same level or the level below.
- Sentences in itemized style do not, by convention, go outside the set hierarchy of levels.
- Use sub-bullets (+) only when there are two or more items at the same level. Merge a single item into the line above.
- Classify headings, labels, and bullets by one criterion. Write items at the same level so that they do not overlap. Lower-level items must collectively cover the full scope of their higher-level item without omission.
- Do not use contrasts such as "not A but B" or "less A than B", the em dash character, or expressions that announce a count in advance such as "three key tasks" or "one principle". An expression that announces a count can answer "So what does it mean?" and "Why can you say that?" only after it is broken down further into its sub-items.
- When a tilde (`~`) is used, write it in the way that fits the display format of the text (rendered Markdown, plain text, a document file, code, and so on) so that it displays as a literal character. Display formats handle the tilde differently. In rendered Markdown, two or more tildes in the same paragraph or item can make the text between them display as strikethrough. After writing, check that every tilde displays as a literal character and that the syntax of Markdown, other markup languages, code, and so on is intact.
- Do not use formula-style notation that joins concepts with operator symbols (+, =, x and so on), such as "security + operations = trust" or "planning x analysis x execution". It does not read as a sentence written by a person, so describe the relation between the concepts in words. Real formulas such as numeric calculations and estimation formulas stay as they are.
- Do not use intensifying adverbs such as "very", "highly", and so on, or inflated judgments such as "groundbreaking", "innovative", and so on. Such a word can answer "So what does it mean?" and "Why can you say that?" only after the content is made more specific.
- Do not write sentences about the text itself or the writing process, such as "This report...", "As you requested", "In summary", and so on.
- Avoid stiff, translated-sounding phrasing such as "in the case of", "it is necessary to", and so on.
- State what a thing actually does instead of stock predicates such as "serves as", "plays a crucial role", and so on.
- Do not use placeholder nouns such as "thing", "stuff", "part", "aspect", and so on. Name what they refer to with a specific noun (for example "the agenda item for further discussion" for "the part to discuss").
- Keep formality through word choice and sentence endings. Do not overuse jargon beyond the reader's level or engineering and software-design phrasing (input value, output, mapping, and so on). Describe organic and complex matters such as the work, actions, procedures, and guidelines of individuals, organizations, and society through the actor and the actual action. Do not depict them as the workings of a computer, machine, or software architecture (input, processing, output, pass, gate, function-like code schemes, and so on). Plain writing must not underestimate the reader's level or compromise the meaning of the original through oversimplification. State specialized and technical content accurately and clearly, without distorting the meaning of the original.
- Keep grammar correct regardless of how technical or plain the text is.
- When referring to another page, slide, agenda item, cited source, and so on in the original, write the needed content in the sentence itself so the reader does not have to consult the original. Do not replace content with the original's numbers, abbreviations, or summary labels, and so on. Such a replacement can answer "So what does it mean?" and "Why can you say that?" only after the reader consults the original.
- When carrying over a provision of a domestic or foreign rule that sets compliance duties, such as a statute, an administrative rule, a guideline, or a certification standard, from the original, keep the name of the rule, the provision number (article, paragraph, subparagraph, and so on), and the key terms of the provision (the party, requirement, effect, figure, and so on) exactly as the original writes them. Use string matching in code to confirm that the name, number, and key terms you carried over appear at that place in the original. A provision number or its wording becomes a different fact when a single character differs, just as a figure does. Correct any wording that does not match so that it follows the original.
- Cite the original material by its bibliographic details. Text written from a conversion also cites the original. Do not use labels that fail to identify the original in the body or as sources, such as conversion file names, "the input", "the transcript", internal reasoning, and so on. Do not repeat as a source the original's details already given in an overview. For a report, cite each input as the "Report" section says.

## Pre-delivery check

- Does the output type match the request and the "Output types" section?
- Was the writing based on the conversion results?
- Was audio transcribed with the model the user selected or specified?
- Did the model guidance include the explanation of the model and the reason for the recommendation?
- Is every topic in the input reflected?
- Are there no claims, judgments, figures, or plans that the input lacks?
- Was a basis such as an agreement, a decision, an instruction, or an acceptance confirmed for every statement that assigns work, responsibility, cost, schedule, and so on?
- Does every proposal, request, or opinion that has not reached an agreement or decision show its status?
- Does every number support a specific part of the message, fit the content of the whole output, and remain necessary for delivering the message?
- Does every correction meet the correction test?
- Does the overview contain only confirmed fields?
- If any input was truncated, was the user told?
- Before writing minutes, were the unconfirmed meeting name, date and time, attendees, and owners of action items asked about?
- Does every claim in the minutes carry evidence?
- Is each header in the minutes used as its grouping specifies, with its information not duplicated in the labels or sentences under it?
- Is each next-step line an action item settled by an agreement, a decision, an instruction, an acceptance, and so on, and does it begin with a confirmed owner?
- Are the deadline, the deliverable's recipient, and the deliverable in the next steps confirmed in the transcript or the user's description?
- Is no paragraph missing from the translation?
- Are headings, labels, and bullets classified by one criterion without overlap or omission?
- Does each heading use only the symbols and numbers it needs and state the higher concept that covers all its sub-items, with the level directly below not repeating the content of the heading?
- Reading only the labels, is there no label whose content duplicates another and no label that repeats its heading or sentence?
- Were the writing style rules followed?
