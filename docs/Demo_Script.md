# FirmIQ Pilot Demo Script (10 Minutes)

*Goal: Deliver a highly curated, focused narrative that proves the value of FirmIQ and demonstrates its key differentiators (speed, grounding, and privacy). Avoid aimless clicking around the interface.*

---

## 1. Introduction & Context Setting (2 minutes)
* **Action:** Start on the main Query Page with a clean slate. No queries run yet.
* **Talking Track:** 
  > "Thank you for your time. Today, I'll walk you through FirmIQ—a legal intelligence engine built specifically for Indian law firms. What you're seeing running right now is entirely local. The AI model and the documents are physically here on this machine. Nothing is sent to the cloud, ensuring absolute client confidentiality."

## 2. Document Ingestion (2 minutes)
* **Action:** Navigate to the **Documents** tab. 
* **Action:** Drag and drop a new PDF (e.g., `Sharma_Associates_Service_Agreement_2023.pdf` or a real document if they provided one) into the Upload Zone.
* **Talking Track:** 
  > "Before we can query, we need to ingest the documents. I'm uploading a Service Agreement. Watch the status indicator. FirmIQ is not just storing this PDF; it's parsing the text, extracting section headings, classifying the document type, and embedding it into our local vector database for instant retrieval. And it's done."

## 3. The Core Query Flow (4 minutes)
* **Action:** Navigate back to the **Query** tab.
* **Action:** Type a specific, factual query into the input box: *"What are the termination clauses and penalties for early termination in the Sharma Associates agreement?"*
* **Action:** Hit Enter. Let the audience watch the stages animate (Searching documents -> Generating answer -> Extracting citations) and stream the answer in real-time.
* **Talking Track:** 
  > "Instead of reading through the entire agreement, I just ask my question. FirmIQ searches the semantic meaning of my query, finds the relevant clauses, and generates a concise answer."
* **Action:** Point out the **Grounding Score** badge.
* **Talking Track:** 
  > "Notice the Grounding Score here. This is our hallucination guardrail. It tells us exactly how confident the system is that this answer is derived *only* from the text. And below the answer, you see these Source Cards. If I click on this citation..." 
* **Action:** Highlight the exact text in the Source Card.
  > "...it takes me directly to Page 4, under the 'Termination' section, highlighting the exact sentence used. You never have to blindly trust the AI; you can always verify its work."

## 4. Multi-lingual / Complex Query [Optional if time permits] (1 minute)
* **Action:** Clear the query and run a quick Hindi/Marathi query, or a cross-document query like *"Compare the penalty clauses across all ingested contracts."*
* **Talking Track:** 
  > "FirmIQ also understands the nuances of Indian legal contexts and can summarize across multiple documents or languages seamlessly."

## 5. Analytics & Wrap-up (1 minute)
* **Action:** Navigate to the **Analytics** tab.
* **Talking Track:** 
  > "Finally, as a firm administrator, you get full visibility into usage. You can see how many queries are run, the average grounding scores, and which documents are most frequently accessed. Everything is audited locally."
  > "That concludes the demo. I'd love to hear your thoughts and answer any questions."
