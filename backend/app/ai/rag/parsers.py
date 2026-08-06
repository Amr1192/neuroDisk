import re
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from typing import Any, Optional

import tiktoken


@dataclass
class ParsedDocument:
    content: str
    metadata: dict[str, Any]
    page_count: int = 0
    word_count: int = 0
    pages: list[str] | None = None


class DocumentParser(ABC):
    @abstractmethod
    def parse(self, content: bytes, filename: str) -> ParsedDocument:
        pass

    @abstractmethod
    def supported_extensions(self) -> set[str]:
        pass


class TextParser(DocumentParser):
    def supported_extensions(self) -> set[str]:
        return {".txt", ".md"}

    def parse(self, content: bytes, filename: str) -> ParsedDocument:
        text = content.decode("utf-8", errors="replace")
        text = self._clean(text)
        words = len(text.split())
        return ParsedDocument(
            content=text,
            metadata={"filename": filename},
            word_count=words,
        )

    def _clean(self, text: str) -> str:
        text = re.sub(r"\r\n", "\n", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()


class PDFParser(DocumentParser):
    def supported_extensions(self) -> set[str]:
        return {".pdf"}

    def parse(self, content: bytes, filename: str) -> ParsedDocument:
        import fitz

        doc = fitz.open(stream=content, filetype="pdf")
        pages = []
        for page in doc:
            pages.append(page.get_text())
        doc.close()

        full_text = "\n\n".join(pages)
        full_text = re.sub(r"\n{3,}", "\n\n", full_text).strip()
        return ParsedDocument(
            content=full_text,
            metadata={"filename": filename},
            page_count=len(pages),
            word_count=len(full_text.split()),
            pages=pages,
        )


class DOCXParser(DocumentParser):
    def supported_extensions(self) -> set[str]:
        return {".docx"}

    def parse(self, content: bytes, filename: str) -> ParsedDocument:
        from docx import Document as DocxDocument

        doc = DocxDocument(BytesIO(content))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        full_text = "\n\n".join(paragraphs)
        return ParsedDocument(
            content=full_text,
            metadata={"filename": filename},
            word_count=len(full_text.split()),
        )


class PPTXParser(DocumentParser):
    def supported_extensions(self) -> set[str]:
        return {".pptx", ".ppt"}

    def parse(self, content: bytes, filename: str) -> ParsedDocument:
        from pptx import Presentation

        prs = Presentation(BytesIO(content))
        slides_text = []
        for slide in prs.slides:
            slide_text = []
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text.strip():
                    slide_text.append(shape.text)
            if slide_text:
                slides_text.append("\n".join(slide_text))

        full_text = "\n\n---\n\n".join(slides_text)
        return ParsedDocument(
            content=full_text,
            metadata={"filename": filename},
            page_count=len(slides_text),
            word_count=len(full_text.split()),
            pages=slides_text,
        )


class CSVParser(DocumentParser):
    def supported_extensions(self) -> set[str]:
        return {".csv"}

    def parse(self, content: bytes, filename: str) -> ParsedDocument:
        import pandas as pd

        df = pd.read_csv(BytesIO(content))
        text = df.to_string(index=False)
        return ParsedDocument(
            content=text,
            metadata={"filename": filename, "columns": list(df.columns), "rows": len(df)},
            word_count=len(text.split()),
        )


class URLParser:
    def parse(self, url: str) -> ParsedDocument:
        import trafilatura

        downloaded = trafilatura.fetch_url(url)
        if not downloaded:
            raise ValueError(f"Could not fetch URL: {url}")

        text = trafilatura.extract(downloaded, include_comments=False, include_tables=True)
        if not text:
            raise ValueError(f"Could not extract content from URL: {url}")

        metadata = trafilatura.extract_metadata(downloaded)
        return ParsedDocument(
            content=text.strip(),
            metadata={
                "url": url,
                "title": metadata.title if metadata else url,
            },
            word_count=len(text.split()),
        )


class ParserRegistry:
    def __init__(self):
        self._parsers: list[DocumentParser] = [
            TextParser(),
            PDFParser(),
            DOCXParser(),
            PPTXParser(),
            CSVParser(),
        ]
        self.url_parser = URLParser()

    def get_parser(self, extension: str) -> Optional[DocumentParser]:
        ext = extension.lower() if extension.startswith(".") else f".{extension.lower()}"
        for parser in self._parsers:
            if ext in parser.supported_extensions():
                return parser
        return None

    def parse_file(self, content: bytes, filename: str) -> ParsedDocument:
        ext = Path(filename).suffix.lower()
        parser = self.get_parser(ext)
        if not parser:
            raise ValueError(f"No parser for extension: {ext}")
        return parser.parse(content, filename)

    def parse_url(self, url: str) -> ParsedDocument:
        return self.url_parser.parse(url)


class TextChunker:
    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
        model: str = "cl100k_base",
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.encoder = tiktoken.get_encoding(model)

    def count_tokens(self, text: str) -> int:
        return len(self.encoder.encode(text))

    def chunk_text(
        self,
        text: str,
        pages: Optional[list[str]] = None,
    ) -> list[dict[str, Any]]:
        if pages:
            return self._chunk_with_pages(pages)
        return self._chunk_recursive(text)

    def _chunk_recursive(self, text: str) -> list[dict[str, Any]]:
        separators = ["\n\n", "\n", ". ", " "]
        chunks = []
        current_chunks = self._split_text(text, separators[0])

        for i, sep in enumerate(separators[1:], 1):
            new_chunks = []
            for chunk in current_chunks:
                if self.count_tokens(chunk) > self.chunk_size:
                    new_chunks.extend(self._split_text(chunk, sep))
                else:
                    new_chunks.append(chunk)
            current_chunks = new_chunks

        merged = self._merge_chunks(current_chunks)
        for idx, chunk in enumerate(merged):
            chunks.append({
                "content": chunk,
                "chunk_index": idx,
                "token_count": self.count_tokens(chunk),
                "page_number": None,
                "metadata": {},
            })
        return chunks

    def _chunk_with_pages(self, pages: list[str]) -> list[dict[str, Any]]:
        chunks = []
        idx = 0
        for page_num, page_text in enumerate(pages, 1):
            page_chunks = self._chunk_recursive(page_text)
            for pc in page_chunks:
                pc["chunk_index"] = idx
                pc["page_number"] = page_num
                chunks.append(pc)
                idx += 1
        return chunks

    def _split_text(self, text: str, separator: str) -> list[str]:
        if separator:
            return [s for s in text.split(separator) if s.strip()]
        return [text]

    def _merge_chunks(self, splits: list[str]) -> list[str]:
        chunks = []
        current = ""
        for split in splits:
            test = f"{current}{split}" if current else split
            if self.count_tokens(test) <= self.chunk_size:
                current = test
            else:
                if current:
                    chunks.append(current.strip())
                current = split
        if current:
            chunks.append(current.strip())

        if self.chunk_overlap > 0 and len(chunks) > 1:
            overlapped = [chunks[0]]
            for i in range(1, len(chunks)):
                prev_tokens = self.encoder.encode(chunks[i - 1])
                overlap_text = self.encoder.decode(prev_tokens[-self.chunk_overlap :])
                overlapped.append(f"{overlap_text}\n{chunks[i]}")
            return overlapped
        return chunks
