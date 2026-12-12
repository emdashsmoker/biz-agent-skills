---
name: md-parser
description: "Converts PDF, Hangul word processor (HWP, HWPX), Word (DOCX), PowerPoint (PPTX), Excel (XLSX, XLS), HTML, CSV, JSON, XML, EPUB, Outlook mail (MSG), Jupyter notebook (IPYNB), ZIP, image, audio, and video files to Markdown (.md). Always use this skill when the user asks to \"convert to markdown\", \"turn this into md\", \"parse this file\", \"extract the text\", \"pull the content out of this file\", or \"read this document\", or whenever the content of an attached file needs to come out as Markdown. Also use it as a preprocessing step that turns documents into text before summarizing, analyzing, or translating them."
license: GPL-3.0-or-later with an output exception. Terms in LICENSE and NOTICE.md
---

# md-parser

> This skill was translated from the Korean original. It may behave differently from what the original intends.

This skill converts document, audio, and video files to Markdown. `scripts/parse.py` does the conversion. The script runs a fixed sequence of engines for each format. If an engine fails or returns an empty result, the script moves on to the next engine. All paths below are relative to the skill folder.

## Installation

Install once before converting.

```bash
python -m pip install "markitdown[pdf,docx,pptx,xlsx,xls,outlook]" pdfplumber "python-hwpx==6.12.0" olefile
python -m pip install --use-pep517 pyhwp
```

To convert audio or video files, also install the transcription packages.

```bash
python -m pip install faster-whisper "av<19"
```

- If the system Python blocks package installation, install into a virtual environment or add `--break-system-packages` to the command.
- pyhwp is published as source only. `--use-pep517` avoids a build error that occurs with the setuptools shipped by some Linux distributions.
- python-hwpx is pinned to 6.12.0. Version 7.0 moved the export_markdown function to a separate package. With 7.0 or later the TextExtractor path runs, and tables do not come out as Markdown tables.
- The decoder bundled with faster-whisper 1.2.1 uses an argument that PyAV 19 removed. The install command therefore pins `av<19`.
- Whisper models are downloaded from Hugging Face on the first transcription. The download needs network access, so tell the user when the environment restricts it.
- If ffmpeg is installed, it decodes the audio first. Without it, the decoder bundled with faster-whisper is used. Image metadata needs exiftool. Other formats convert normally without exiftool.

## Running

Use the file the user attached or pointed to as input.

```bash
python scripts/parse.py <input file> <output folder>/<original file name>_parsed.md
python scripts/parse.py <input file> <output folder> --chunk --chunk-size 2000
```

- The default output is a single file named `<original file name>_parsed.md`.
- Add `--chunk` only when the user asks for "chunks", "chunking", or "splitting". The default size is 2,000 characters.
- Chunks are split at headings (#) first. Pieces larger than 1.5 times the target size are split again at paragraph boundaries.
- For audio and video files, follow the model choice steps in "Audio transcription" below first.

## Output files

Every output file starts with a YAML header. The fields are the source file name (source), the extension (format), the conversion time (parsed_at), the engine used (engine), and the character count (char_count). Chunk files also get the chunk number (chunk) and the total number of chunks (total_chunks). Output files for audio and video also get the full length (duration), the detected language (language), the language detection probability (language_probability), the transcription model (model), and the decoder (decoder).

| File | Created when | Content |
|---|---|---|
| `<original file name>_parsed.md`, or files starting at `<original file name>_chunk_001.md` | Always | Body text |
| `<original file name>_tables.md` | A PDF contains detected tables | Tables extracted by pdfplumber |
| `<original file name>_fulltext.md` | An HWP body still contains `<표>` or `<그림>`, or an HWPX file has text inside shapes such as text boxes | Full text including text inside tables and shapes. Table layout is not kept |

## Engines by format

| Format | Engine order | Result |
|---|---|---|
| PDF (.pdf) | markitdown, pdfplumber for the table file | Table layout can break in the body text, so check tables in `_tables.md`. pdfplumber splits cells along ruled lines, so tables without lines can come out with misaligned cells |
| Hangul HWPX (.hwpx) | python-hwpx export_markdown, python-hwpx TextExtractor, direct reading of section XML | Tables come out as Markdown tables. export_markdown does not output text inside shapes, so that text goes to `_fulltext.md`. If the chain falls back to direct XML reading, tables are collected after the body text |
| Hangul HWP (.hwp) | pyhwp hwp5txt, direct reading of the HWP 5.0 structure with olefile | hwp5txt replaces tables and shapes with `<표>` (table) and `<그림>` (picture) and omits their content. That content goes to `_fulltext.md`. Only hwp5txt can read distribution documents |
| Other documents (.docx .pptx .xlsx .xls .csv .html .htm .epub .ipynb .msg .rss .atom .txt .md .json .jsonl .xml .zip) | markitdown | Headings, lists, tables, and links become Markdown syntax. Text files are copied as-is apart from whitespace cleanup. ZIP files have each contained file converted one by one |
| Images (.jpg .jpeg .png) | markitdown | With exiftool installed, only EXIF metadata comes out. Text inside the image is not extracted |
| Audio and video (.ogg .opus .m4a .aac .mp3 .wav .flac .wma .webm .amr .mp4 .mkv .avi .mov) | faster-whisper | Transcribed on the user's machine, one paragraph per transcript segment. Follow "Audio transcription" below |

markitdown does not support legacy Word (.doc), legacy PowerPoint (.ppt), .gif, or .webp. Ask the user for a copy saved as .docx, .pptx, or .png.

## Audio transcription

Audio and video files are transcribed with the Whisper models published by OpenAI. The script decodes the file to 16 kHz mono and transcribes it in int8 on the CPU of the user's machine. The audio therefore stays on the user's machine.

```bash
python scripts/parse.py <audio or video file> --probe
python scripts/parse.py <audio or video file> <output folder>/<original file name>_parsed.md --model small --language en
```

| Option | Default | Purpose |
|---|---|---|
| `--probe` | off | Estimates the transcription time of each model on this machine from a sample transcription and prints it as JSON. Omit the output path |
| `--model` | tiny | Whisper model size |
| `--language` | detected automatically | Audio language code (e.g. ko, en) |
| `--beam-size` | 5 | Beam search size |
| `--start`, `--end` | whole file | Processing range (e.g. 00:10:00) |
| `--timestamps` | off | Prefixes each transcript segment with a time |

- If the user asks for times, add `--timestamps`. If the user asks for one part only, process that range with `--start` and `--end`.
- Once the audio language is known, set it with `--language`. Without `--language`, the script detects the language 30 seconds at a time from the start of the recording. A long silence at the start can lead to a wrong language.
- If a ZIP file contains audio or video files, the script stops and returns exit code 2. This keeps markitdown from sending audio inside a ZIP file to an external speech recognition service. Extract the archive, run the script on each file, and deliver the output files together.

### Choosing a transcription model

Whisper comes in several model sizes. Larger models recognize speech more accurately and take more time and memory. The same model can take very different times on different machines. Measure the processing speed on the machine that will transcribe first. The user then compares time and accuracy from the measurement and chooses a model. If the user named a model in the request, skip the steps below and transcribe with that model.

1. Run a probe with `--probe`. Give `--start`, `--end`, `--language`, and `--beam-size` the same values as the real transcription. The script transcribes 60 seconds from the middle of the range with tiny to measure the speed. The expected time range per model, calculated from the measurement, is written to `estimates`.
2. Pick a recommended model with the criteria below.
    - First set the accuracy the result needs. Converted output is delivered without correcting misrecognized words. A reader who uses the text as it is needs high accuracy. Follow-up work such as summarizing or analyzing corrects misrecognized words from the surrounding sentences, so lower accuracy is enough.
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

## Checking results

Check the engine and character count in the `[INFO] engine: ... | characters: ...` line of the log, then report the result to the user.

| Situation | Response |
|---|---|
| Character count of a document is 0 | The file is likely a scanned PDF or an image. Tell the user that a text recognition (OCR) tool is needed |
| Character count of audio or video is 0 | The range likely has no speech, or the file has no audio track. Ask the user to check the `--start` and `--end` values and the source file |
| `transcription package missing` with an install command | Run the printed install command, then try again |
| `parsing failed` with a message that the format is unsupported | Use the format table above to ask for a copy saved in a convertible format |
| Password-protected file | The script has no password option. Ask for a copy with the password removed |
| Rows and columns of HWP tables are needed | `_fulltext.md` only holds the text inside tables. Ask for a copy saved as HWPX in the Hangul word processor |
| The log shows an engine switch (`switching to next engine`) | Compare the engine field of the output file with the result column of the format table and tell the user about any quality difference |

Save the output files where the user can download them. If `_tables.md` or `_fulltext.md` is created, deliver it together with the body file and explain the purpose of each file in one line.

## Hancom specification notice

Direct HWP reading follows the HWP 5.0 document format published by Hancom.

본 제품은 한컴의 HWP 문서 파일(.hwp) 공개 문서를 참고하여 개발하였습니다.
(This product was developed with reference to the HWP document file (.hwp) specification published by Hancom.)
