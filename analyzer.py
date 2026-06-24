import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import re

class ContentGapAnalyzer:
    def __init__(self):
        # Load a highly efficient, lightweight local embedding model
        self.model = SentenceTransformer('all-MiniLM-L6-v2')

    def _split_into_chunks(self, text: str, max_words: int = 150) -> list:
        """Splits raw markdown/text into clean semantic chunks (paragraphs/sentences)."""
        # Clean up excessive whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        words = text.split(' ')
        chunks = []
        
        for i in range(0, len(words), max_words):
            chunk = " ".join(words[i:i + max_words])
            if len(chunk.split()) > 10:  # Skip useless fragments
                chunks.append(chunk)
        return chunks

    def calculate_gaps(self, your_content: str, competitor_pages: list, similarity_threshold: float = 0.45) -> list:
        """
        Compares competitor content chunks against your content.
        Returns competitor chunks that have LOW similarity to your existing content.
        """
        if not your_content.strip():
            # If your site has no content yet, everything competitors talk about is a gap!
            all_gaps = []
            for comp in competitor_pages:
                all_gaps.extend(self._split_into_chunks(comp['markdown']))
            return list(set(all_gaps))[:10] # Limit to top 10 for prompt efficiency

        # 1. Chunk and embed YOUR content
        your_chunks = self._split_into_chunks(your_content)
        if not your_chunks:
            return []
        your_embeddings = self.model.encode(your_chunks)

        content_gaps = []

        # 2. Process each competitor
        for comp in competitor_pages:
            comp_chunks = self._split_into_chunks(comp['markdown'])
            if not comp_chunks:
                continue
            
            comp_embeddings = self.model.encode(comp_chunks)
            
            # 3. Calculate similarity matrix (Competitors vs You)
            sim_matrix = cosine_similarity(comp_embeddings, your_embeddings)
            
            # For each competitor chunk, find its highest similarity score to YOUR content
            for idx, comp_chunk in enumerate(comp_chunks):
                max_sim = np.max(sim_matrix[idx])
                
                # If the maximum similarity is below our threshold, it's a content gap!
                if max_sim < similarity_threshold:
                    content_gaps.append({
                        "source_url": comp['url'],
                        "gap_content": comp_chunk,
                        "score": float(max_sim)
                    })

        # Sort by unique gaps (lowest similarity score first = biggest gap)
        content_gaps = sorted(content_gaps, key=lambda x: x['score'])
        return content_gaps[:8] # Return top 8 most critical structural gaps