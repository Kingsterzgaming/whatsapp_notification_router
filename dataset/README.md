# Dataset Directory Instructions

This directory is designated for storing the official competition datasets for the **WhatsApp Message Notification Router** system.

> **CRITICAL RULE**: Do not create fake, mock, or sample data here. Upload ONLY the official competition files.

---

## Required Files

Please upload the following dataset files directly into this `dataset/` directory using the **AI Studio Project File Explorer** (NOT as chat attachments):

1. **`messages.csv`**  
   Primary incoming messages to be evaluated and routed.

2. **`sample_messages.csv`**  
   Sample messages dataset for validation and benchmarking.

3. **`users.csv`**  
   User profiles and notification preference configurations.

4. **`groups.csv`**  
   Metadata and configurations for WhatsApp groups.

5. **`group_members.csv`**  
   Mappings between users and WhatsApp groups.

6. **`business_accounts.csv`**  
   Business entity profiles and categories.

7. **`user_business_history.csv`**  
   User interaction and transactional history with business accounts.

8. **`message_history.csv`**  
   Historical record of past user messages and interactions.

9. **`message_events.csv`**  
   Event logs associated with message delivery and interactions.

10. **`images.csv`**  
    Metadata and references for image media attachments.

11. **`voice_notes.csv`**  
    Metadata and references for voice note media attachments.

12. **`daily_notification_summary.csv`**  
    Summary metrics and logs of daily notification dispatches.

13. **`output.csv`**  
    Target structure / ground truth format for notification routing decisions.

---

## Media Files Directory

Upload all associated media files (images, audio files, voice notes) into:

`dataset/media/`

---

## Note on Upload Workflow

- All files uploaded to this directory will be treated as **READ-ONLY** by the system pipelines.
- Do not paste CSV contents directly into the chat. Use the File Explorer tree view to place files inside `dataset/`.
