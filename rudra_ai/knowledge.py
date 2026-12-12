"""Approved local document ingestion and source-aware full-text search."""
import csv, hashlib, html, io, json, re, sqlite3
from datetime import datetime, timezone
from pathlib import Path

SUPPORTED = {".txt", ".md", ".csv", ".json", ".html", ".htm", ".pdf", ".docx"}

class KnowledgeError(ValueError):
    pass

class KnowledgeStore:
    """Local SQLite knowledge library. Documents are indexed only after explicit approval."""
    def __init__(self, path="rudra_knowledge.sqlite3"):
        self.path = str(path)
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        with self._db() as db:
            db.execute("CREATE TABLE IF NOT EXISTS documents (id INTEGER PRIMARY KEY, name TEXT NOT NULL, digest TEXT NOT NULL UNIQUE, added_at TEXT NOT NULL, source_type TEXT NOT NULL)")
            db.execute("CREATE TABLE IF NOT EXISTS chunks (id INTEGER PRIMARY KEY, document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE, page INTEGER, chunk_index INTEGER NOT NULL, content TEXT NOT NULL)")
            db.execute("CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(content, content='chunks', content_rowid='id')")
            db.executescript("""
            CREATE TRIGGER IF NOT EXISTS chunks_ai AFTER INSERT ON chunks BEGIN INSERT INTO chunks_fts(rowid,content) VALUES(new.id,new.content); END;
            CREATE TRIGGER IF NOT EXISTS chunks_ad AFTER DELETE ON chunks BEGIN INSERT INTO chunks_fts(chunks_fts,rowid,content) VALUES('delete',old.id,old.content); END;
            CREATE TRIGGER IF NOT EXISTS chunks_au AFTER UPDATE ON chunks BEGIN INSERT INTO chunks_fts(chunks_fts,rowid,content) VALUES('delete',old.id,old.content); INSERT INTO chunks_fts(rowid,content) VALUES(new.id,new.content); END;
            """)

    def _db(self):
        db=sqlite3.connect(self.path); db.execute("PRAGMA foreign_keys=ON"); return db

    @staticmethod
    def _extract(name, raw):
        ext=Path(name).suffix.lower()
        if ext not in SUPPORTED: raise KnowledgeError(f"Unsupported file type: {ext or '(no extension)'}")
        if ext==".pdf":
            try: from pypdf import PdfReader
            except ImportError as exc: raise KnowledgeError("PDF support needs optional pypdf") from exc
            reader=PdfReader(io.BytesIO(raw)); return [(i+1,p.extract_text() or "") for i,p in enumerate(reader.pages)]
        if ext==".docx":
            try: from docx import Document
            except ImportError as exc: raise KnowledgeError("DOCX support needs optional python-docx") from exc
            doc=Document(io.BytesIO(raw)); return [(None,"\n".join(p.text for p in doc.paragraphs))]
        text=raw.decode("utf-8-sig")
        if ext in (".html",".htm"):
            text=re.sub(r"(?is)<(script|style).*?>.*?</\1>"," ",text)
            text=html.unescape(re.sub(r"(?s)<[^>]+>"," ",text))
        elif ext==".json":
            try: text=json.dumps(json.loads(text),ensure_ascii=False,indent=2)
            except json.JSONDecodeError as exc: raise KnowledgeError(f"Invalid JSON: {exc}") from exc
        elif ext==".csv":
            text="\n".join(" | ".join(c.strip() for c in row) for row in csv.reader(io.StringIO(text)))
        return [(None,text)]

    @staticmethod
    def _chunks(text,size=1200,overlap=150):
        text=re.sub(r"\s+"," ",text).strip()
        if not text: return []
        out=[]; start=0
        while start<len(text):
            end=min(len(text),start+size)
            if end<len(text):
                boundary=text.rfind(" ",start+size//2,end)
                if boundary>start: end=boundary
            out.append(text[start:end])
            if end==len(text): break
            start=max(start+1,end-overlap)
        return out

    def add_file(self,name,raw,approved=False):
        if not approved: raise PermissionError("Knowledge ingestion requires explicit user approval")
        if not name or Path(name).name!=name: raise KnowledgeError("Use a plain file name, not a path")
        if len(raw)>25*1024*1024: raise KnowledgeError("Files larger than 25 MiB are not accepted")
        digest=hashlib.sha256(raw).hexdigest()
        pages=self._extract(name,raw)
        prepared=[(page,i,chunk) for page,content in pages for i,chunk in enumerate(self._chunks(content))]
        if not prepared: raise KnowledgeError("No extractable text found in this file")
        with self._db() as db:
            cur=db.execute("INSERT OR IGNORE INTO documents(name,digest,added_at,source_type) VALUES(?,?,?,?)",(name,digest,datetime.now(timezone.utc).isoformat(),Path(name).suffix.lower()))
            if cur.rowcount==0: return {"status":"duplicate","name":name,"chunks":0}
            doc_id=cur.lastrowid
            db.executemany("INSERT INTO chunks(document_id,page,chunk_index,content) VALUES(?,?,?,?)",[(doc_id,p,i,c) for p,i,c in prepared])
        return {"status":"indexed","name":name,"chunks":len(prepared),"pages":len(pages)}

    def search(self,query,limit=5):
        terms=re.findall(r"[\w]+",query,flags=re.UNICODE)
        if not terms: return []
        expression=" OR ".join('"'+t.replace('"','""')+'"' for t in terms[:12])
        with self._db() as db:
            rows=db.execute("""SELECT d.name,c.page,c.content FROM chunks_fts
            JOIN chunks c ON c.id=chunks_fts.rowid JOIN documents d ON d.id=c.document_id
            WHERE chunks_fts MATCH ? ORDER BY bm25(chunks_fts) LIMIT ?""",(expression,int(limit))).fetchall()
        return [{"document":r[0],"page":r[1],"content":r[2]} for r in rows]

    def list_documents(self):
        with self._db() as db:
            rows=db.execute("SELECT d.name,d.added_at,d.source_type,COUNT(c.id) FROM documents d LEFT JOIN chunks c ON c.document_id=d.id GROUP BY d.id ORDER BY d.id DESC").fetchall()
        return [{"name":r[0],"added_at":r[1],"type":r[2],"chunks":r[3]} for r in rows]

    def export(self):
        """Export indexed documents and extracted text as portable JSON data."""
        with self._db() as db:
            rows=db.execute("SELECT d.name,d.digest,d.added_at,d.source_type,c.page,c.chunk_index,c.content FROM documents d JOIN chunks c ON c.document_id=d.id ORDER BY d.id,c.chunk_index").fetchall()
        result={}
        for name,digest,added,kind,page,index,content in rows:
            item=result.setdefault(name,{"name":name,"sha256":digest,"added_at":added,"type":kind,"chunks":[]})
            item["chunks"].append({"page":page,"index":index,"content":content})
        return list(result.values())

    def backup(self,destination):
        """Create a consistent local SQLite backup at destination."""
        target=sqlite3.connect(str(destination))
        try:
            with self._db() as source: source.backup(target)
        finally: target.close()
        return str(destination)

    def delete_document(self,name,approved=False):
        if not approved: raise PermissionError("Deleting knowledge requires explicit approval")
        with self._db() as db: return db.execute("DELETE FROM documents WHERE name=?",(name,)).rowcount>0
