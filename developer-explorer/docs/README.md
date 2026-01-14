# Document Storage

Place your documents in this folder using subfolders for organization.

## Supported Formats

- **PDF** (.pdf) - Including scanned documents (OCR enabled)
- **Word** (.docx, .doc)
- **PowerPoint** (.pptx)
- **Excel** (.xlsx)
- **HTML** (.html)
- **Markdown** (.md)

## Recommended Structure

Organize documents into logical subfolders for easier navigation:

```
docs/
├── contracts/
│   ├── service_agreement.pdf
│   ├── nda.docx
│   └── partnership_agreement.pdf
├── reports/
│   ├── q1_2024.pdf
│   ├── q2_2024.pdf
│   └── annual_analysis.xlsx
├── specifications/
│   ├── requirements.md
│   ├── architecture.md
│   └── api_docs.html
├── legal/
│   ├── terms_of_service.pdf
│   └── privacy_policy.docx
└── research/
    ├── market_analysis.pdf
    └── competitor_research.pptx
```

## Tips for Better Search Results

1. **Use Descriptive Filenames**: `service_agreement_acme_2024.pdf` is better than `doc1.pdf`

2. **Organize by Category**: Group related documents in subfolders

3. **Keep It Clean**: Remove duplicate or outdated documents

4. **Size Considerations**:
   - Individual files: Up to 100MB work well
   - Total folder: No hard limit, but 1000+ documents may slow initial scans

5. **Document Quality**:
   - PDFs: Text-based PDFs are faster than scanned (OCR takes longer)
   - Images: Embed in supported formats (PDF, DOCX, PPTX)

## How the Agent Uses This Folder

1. **Auto-Discovery**: The backend automatically scans this entire folder
2. **Parallel Processing**: Multiple documents are analyzed simultaneously
3. **Smart Navigation**: The agent navigates subfolders based on your query
4. **Caching**: Frequently accessed documents are cached for speed

## Example Queries

Based on the structure above, you can ask:

- "What contracts do we have with Acme Corp?"
- "Summarize all Q1 reports"
- "What are the technical requirements in specifications?"
- "Compare Q1 and Q2 revenue"
- "What privacy policies are mentioned in legal documents?"

## Adding New Documents

1. Drop files into appropriate subfolder
2. No need to restart - the agent scans on each query
3. Cache automatically updates when files change

## Security Note

- This folder is **local only** - no documents are uploaded to cloud
- API calls to Google Gemini only include extracted text snippets
- All document content stays on your machine

## Need Help?

See the main README.md in the parent directory for:
- Setup instructions
- Query examples
- Troubleshooting
- Performance tips
