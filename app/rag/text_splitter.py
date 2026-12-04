from langchain_text_splitters import RecursiveCharacterTextSplitter


text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200,
    separators=["\n\n", "\n", " ", ""]
)


def split_document(pages):

    chunks = []

    for page in pages:

        page_chunks = text_splitter.split_text(
            page["content"]
        )

        for chunk in page_chunks:

            if chunk.strip():

                chunks.append({
                    "content": chunk,
                    "page_number": page["page_number"]
                })

    return chunks