# Silver Tier AI Employee: Complete Templates & Claude Prompts

## 📁 Template Files for Each Workflow Stage

---

## 1️⃣ NEEDS_ACTION Templates

### Template 1.1: Email Action Item
**Filename Pattern:** `EMAIL_{message_id}_{timestamp}.md`
**Location:** `AI_Employee_Vault/Needs_Action/`

```markdown
---
type: email
source_id: "msg_abc123"
from: "client@example.com"
from_name: "John Client"
subject: "Project Update Request"
received: "2026-02-07T10:30:00Z"
priority: high
status: pending
requires_approval: true
---

## Email Content

Hi there,

Can you send me the latest project update? I need it for tomorrow's meeting.

Thanks,
John

## Context
- Sender: Regular client (known contact)
- Topic: Project update request
- Urgency: Tomorrow's meeting

## Suggested Actions
- [ ] Review project status in vault
- [ ] Draft update email response
- [ ] Get approval before sending
- [ ] Send response within 24 hours

## Company Handbook Rules Applied
- Rule: Always respond to clients within 24 hours
- Rule: Project updates require approval before sharing
```

---

### Template 1.2: WhatsApp Action Item
**Filename Pattern:** `WHATSAPP_{message_sid}_{timestamp}.md`
**Location:** `AI_Employee_Vault/Needs_Action/`

```markdown
---
type: whatsapp_message
source_id: "SM87c9c4c722d4478eb2c61bb4abc1234"
from: "whatsapp:+14155238886"
from_name: "Client A"
received: "2026-02-07T11:15:00Z"
priority: urgent
status: pending
requires_approval: true
keywords_detected: ["urgent", "invoice"]
---

## Message Content

Hi! This is urgent. Can you send me the invoice for last month's work? I need it ASAP for accounting.

## Context
- Platform: WhatsApp
- Urgency: URGENT keyword detected
- Topic: Invoice request
- Deadline: ASAP

## Suggested Actions
- [ ] Locate last month's invoice in vault
- [ ] Verify invoice details (amount, dates, items)
- [ ] Create approval request for sending invoice
- [ ] Send invoice PDF via WhatsApp after approval

## Company Handbook Rules Applied
- Rule: "urgent" keyword triggers high priority
- Rule: All invoice sharing requires approval
- Rule: Respond to urgent messages within 2 hours
```

---

### Template 1.3: LinkedIn Scheduled Post
**Filename Pattern:** `LINKEDIN_scheduled_post_{date}_{timestamp}.md`
**Location:** `AI_Employee_Vault/Needs_Action/`

```markdown
---
type: linkedin_post
source_id: "scheduled_monday_post"
scheduled_for: "2026-02-10T09:00:00Z"
created: "2026-02-07T12:00:00Z"
priority: medium
status: pending
requires_approval: true
post_type: business_update
---

## Post Content Strategy

**Topic:** Weekly business wins and lessons learned

**Based on vault analysis:**
- Completed 3 client projects this week
- New client onboarded (Client B)
- Revenue increased 15% vs last week

## Draft Post

🚀 Week in Review: 3 client projects shipped, 1 new partnership, and valuable lessons learned!

This week we:
✅ Delivered Project Alpha ahead of schedule
✅ Welcomed Client B to our roster
✅ Improved our workflow efficiency by 20%

Key lesson: Clear communication = happy clients. When we doubled our update frequency, client satisfaction scores jumped significantly.

What's your #1 productivity tip for client work?

#BusinessGrowth #ClientSuccess #Productivity #SmallBusiness

## Post Details
- Target audience: Potential clients + peers
- Call to action: Comment engagement
- Hashtags: 4 relevant tags
- Estimated reach: 500-1000

## Suggested Actions
- [ ] Review draft for tone and accuracy
- [ ] Verify all metrics mentioned are correct
- [ ] Get approval before scheduling
- [ ] Schedule for Monday 9 AM (optimal engagement time)

## Company Handbook Rules Applied
- Rule: Post on Mondays and Thursdays
- Rule: Always include actionable insights
- Rule: 3-5 hashtags per post
- Rule: Focus on business value, not self-promotion
```

---

## 2️⃣ PLANS Templates

### Template 2.1: Email Response Plan
**Filename Pattern:** `PLAN_email_response_{action_id}.md`
**Location:** `AI_Employee_Vault/Plans/`

```markdown
---
type: plan
action_item_id: "EMAIL_msg_abc123_20260207_103000"
created: "2026-02-07T10:35:00Z"
status: ready_for_approval
estimated_time: "10 minutes"
requires_approval: true
---

## Objective
Respond to client's project update request with comprehensive status report

## Context Analysis

**What client asked for:**
- Latest project update
- Needed for tomorrow's meeting

**What we know from vault:**
- Project Alpha: 85% complete, on schedule
- Milestone 3 delivered yesterday
- Next milestone due Feb 15
- No blockers currently

**Company Handbook guidance:**
- Always respond to clients within 24 hours ✓
- Include specific metrics in updates ✓
- Project updates require approval ✓

## Recommended Actions

### Step 1: Gather Information
- [x] Check project status in vault
- [x] Review recent milestones
- [x] Identify any blockers
- [x] Calculate percentage complete

### Step 2: Draft Response
- [ ] Write professional email
- [ ] Include current status (85% complete)
- [ ] Mention completed milestones
- [ ] Provide next milestone timeline
- [ ] Offer follow-up call if needed

### Step 3: Approval Workflow
- [ ] Create approval request with draft
- [ ] Wait for human approval
- [ ] Send via email_mcp after approval

### Step 4: Follow-up
- [ ] Log email sent to audit log
- [ ] Mark action item as complete
- [ ] Move to Done folder

## Draft Email Content

Subject: Project Alpha Update - 85% Complete, On Track

Hi John,

Thanks for reaching out! Here's the latest on Project Alpha:

**Current Status:**
- Overall Progress: 85% complete
- Timeline: On schedule for Feb 28 delivery
- Latest Milestone: Milestone 3 delivered yesterday (Feb 6)

**Recent Accomplishments:**
- Core functionality implemented and tested
- User interface refinement completed
- Performance optimization in progress

**Next Steps:**
- Milestone 4 (final features): Due Feb 15
- QA testing phase: Feb 16-22
- Final delivery: Feb 28

**No Blockers:** Everything is progressing smoothly.

Would you like me to schedule a quick call to discuss any specific aspects for your meeting?

Best regards

## Reasoning

**Why this approach:**
1. Provides specific metrics (85%, dates) - builds credibility
2. Shows proactive communication - strengthens relationship
3. Offers call option - demonstrates availability
4. Professional tone - maintains business standards

**Alternative approaches considered:**
- Brief one-line response → Rejected: Too casual for client
- Detailed technical report → Rejected: Too much detail for meeting prep

**Risk mitigation:**
- Approval required before sending sensitive project details
- Accurate metrics prevent miscommunication

## Next Action
Create approval request in Pending_Approval folder
```

---

### Template 2.2: WhatsApp Invoice Delivery Plan
**Filename Pattern:** `PLAN_whatsapp_invoice_{action_id}.md`
**Location:** `AI_Employee_Vault/Plans/`

```markdown
---
type: plan
action_item_id: "WHATSAPP_SM87c9c4_20260207_111500"
created: "2026-02-07T11:20:00Z"
status: ready_for_approval
estimated_time: "5 minutes"
urgency: high
requires_approval: true
---

## Objective
Send January invoice to Client A via WhatsApp in response to urgent request

## Context Analysis

**Client Request:**
- "Send me the invoice for last month's work"
- Urgency: "ASAP" mentioned
- Purpose: Accounting deadline
- Platform: WhatsApp (client's preference)

**What we have:**
- Invoice #2026-001 for January work
- Amount: $2,450.00
- Status: Finalized and approved
- Format: PDF ready to send

**Company Handbook guidance:**
- Urgent requests get priority (2 hour response time) ✓
- All invoice sharing requires approval ✓
- WhatsApp OK for existing clients ✓

## Recommended Actions

### Step 1: Verify Invoice
- [x] Locate invoice: /AI_Employee_Vault/Invoices/2026-01_Client_A.pdf
- [x] Verify details correct
- [x] Confirm payment terms clear
- [x] Check file size (under WhatsApp limit)

### Step 2: Draft Message
- [ ] Write professional WhatsApp message
- [ ] Confirm invoice details
- [ ] Provide payment instructions
- [ ] Set clear payment deadline

### Step 3: Approval Workflow
- [ ] Create approval request with invoice preview
- [ ] Wait for human approval
- [ ] Send via browser_mcp (Twilio) after approval

### Step 4: Follow-up
- [ ] Confirm delivery via Twilio API
- [ ] Log action to audit log
- [ ] Set reminder for payment follow-up
- [ ] Move to Done folder

## Draft WhatsApp Message

Hi! Here's your January invoice as requested.

📄 Invoice #2026-001
💰 Amount: $2,450.00
📅 Date: January 2026
⏰ Due: February 15, 2026

Payment via:
- Bank transfer: [Account details]
- PayPal: [Email]

Let me know if you need any clarification!

## Invoice Details
- Filename: 2026-01_Client_A.pdf
- File size: 245 KB (within WhatsApp limit)
- Services: Web development (40 hours @ $61.25/hr)
- Tax: Included
- Payment terms: Net 15 days

## Reasoning

**Why this approach:**
1. Quick response to urgent request - maintains client satisfaction
2. Clear payment details - prevents confusion
3. Professional formatting - maintains standards even on WhatsApp
4. Approval required - protects sensitive financial info

**Risk mitigation:**
- Approval required before sharing invoice
- Verify correct recipient (Client A)
- Confirm invoice finalized and accurate

## Next Action
Create approval request in Pending_Approval folder with invoice preview
```

---

## 3️⃣ PENDING_APPROVAL Templates

### Template 3.1: Email Send Approval
**Filename Pattern:** `APPROVAL_email_{recipient}_{timestamp}.md`
**Location:** `AI_Employee_Vault/Pending_Approval/`

```markdown
---
type: approval_request
action_type: send_email
action_item_id: "EMAIL_msg_abc123_20260207_103000"
plan_id: "PLAN_email_response_EMAIL_msg_abc123"
requested_at: "2026-02-07T10:40:00Z"
expires_at: "2026-02-08T10:40:00Z"
status: pending
priority: high
---

## ⚠️ APPROVAL REQUIRED: Email to Client

**Action:** Send project update email to client@example.com

**Urgency:** Client needs this for tomorrow's meeting

---

## 📧 Email Preview

**To:** client@example.com (John Client)  
**Subject:** Project Alpha Update - 85% Complete, On Track  
**Attachments:** None  

**Body:**
```
Hi John,

Thanks for reaching out! Here's the latest on Project Alpha:

**Current Status:**
- Overall Progress: 85% complete
- Timeline: On schedule for Feb 28 delivery
- Latest Milestone: Milestone 3 delivered yesterday (Feb 6)

**Recent Accomplishments:**
- Core functionality implemented and tested
- User interface refinement completed
- Performance optimization in progress

**Next Steps:**
- Milestone 4 (final features): Due Feb 15
- QA testing phase: Feb 16-22
- Final delivery: Feb 28

**No Blockers:** Everything is progressing smoothly.

Would you like me to schedule a quick call to discuss any specific aspects for your meeting?

Best regards
```

---

## ✅ TO APPROVE

**Move this file to:** `AI_Employee_Vault/Approved/`

The email will be sent within 10 seconds of approval.

---

## ❌ TO REJECT

**Move this file to:** `AI_Employee_Vault/Rejected/`

**Optionally, add rejection reason below:**
```
Rejection reason: [Your reason here]
Suggested changes: [What should be different]
```

---

## 📊 Impact Analysis

**If approved:**
- ✅ Client gets update before tomorrow's meeting
- ✅ Maintains 24-hour response time commitment
- ✅ Strengthens client relationship
- ⚠️ Shares project status details (verified as accurate)

**If rejected:**
- ❌ Miss client's deadline for tomorrow's meeting
- ❌ May appear unresponsive
- ✅ Opportunity to revise message if needed

---

## 🔍 Details Verified

- ✅ Recipient email verified: client@example.com
- ✅ Project metrics accurate (checked vault)
- ✅ No confidential information disclosed
- ✅ Professional tone maintained
- ✅ Follows Company Handbook guidelines

---

## 🕐 Approval Deadline

**Expires:** 2026-02-08 10:40 AM (24 hours)

After expiration, this request will move to Rejected automatically.
```

---

### Template 3.2: WhatsApp Send Approval
**Filename Pattern:** `APPROVAL_whatsapp_{recipient}_{timestamp}.md`
**Location:** `AI_Employee_Vault/Pending_Approval/`

```markdown
---
type: approval_request
action_type: send_whatsapp
action_item_id: "WHATSAPP_SM87c9c4_20260207_111500"
plan_id: "PLAN_whatsapp_invoice_WHATSAPP_SM87c9c4"
requested_at: "2026-02-07T11:25:00Z"
expires_at: "2026-02-07T13:25:00Z"
status: pending
priority: urgent
attachment_path: "/AI_Employee_Vault/Invoices/2026-01_Client_A.pdf"
---

## ⚠️ URGENT APPROVAL: WhatsApp Message + Invoice

**Action:** Send January invoice to Client A via WhatsApp

**Urgency:** Client requested "ASAP" for accounting deadline

---

## 💬 WhatsApp Message Preview

**To:** whatsapp:+14155238886 (Client A)  
**Attachment:** 2026-01_Client_A.pdf (245 KB)

**Message:**
```
Hi! Here's your January invoice as requested.

📄 Invoice #2026-001
💰 Amount: $2,450.00
📅 Date: January 2026
⏰ Due: February 15, 2026

Payment via:
- Bank transfer: [Account details]
- PayPal: [Email]

Let me know if you need any clarification!
```

---

## 📄 Invoice Preview

**Invoice Details:**
- Invoice Number: #2026-001
- Client: Client A
- Period: January 2026
- Amount: $2,450.00
- Services: Web development (40 hours @ $61.25/hr)
- Due Date: February 15, 2026
- Status: Finalized ✓

**File:** `/AI_Employee_Vault/Invoices/2026-01_Client_A.pdf`

---

## ✅ TO APPROVE

**Move this file to:** `AI_Employee_Vault/Approved/`

WhatsApp message + invoice will be sent via Twilio immediately.

---

## ❌ TO REJECT

**Move this file to:** `AI_Employee_Vault/Rejected/`

**Add reason:**
```
Rejection reason: [Your reason]
```

---

## 📊 Impact Analysis

**If approved:**
- ✅ Client gets invoice for accounting deadline
- ✅ Maintains 2-hour urgent response time
- ✅ Professional service delivery
- ⚠️ Shares financial document (verified accurate)

**If rejected:**
- ❌ Client misses accounting deadline
- ❌ Damages professional relationship
- ⚠️ Alternative: Email invoice instead?

---

## 🔍 Verification Checklist

- ✅ Recipient verified: Client A (existing client)
- ✅ Invoice verified: #2026-001 finalized
- ✅ Amount verified: $2,450.00 correct
- ✅ Payment terms verified: Net 15 days
- ✅ File size OK: 245 KB (under WhatsApp limit)
- ✅ Professional tone: Appropriate for WhatsApp

---

## 🕐 Approval Deadline

**Expires:** 2026-02-07 1:25 PM (2 hours - URGENT)

Client needs this ASAP. Quick approval appreciated!
```

---

### Template 3.3: LinkedIn Post Approval
**Filename Pattern:** `APPROVAL_linkedin_post_{date}_{timestamp}.md`
**Location:** `AI_Employee_Vault/Pending_Approval/`

```markdown
---
type: approval_request
action_type: publish_linkedin
action_item_id: "LINKEDIN_scheduled_monday_post"
plan_id: "PLAN_linkedin_post_20260210"
requested_at: "2026-02-07T12:05:00Z"
scheduled_publish: "2026-02-10T09:00:00Z"
expires_at: "2026-02-09T09:00:00Z"
status: pending
priority: medium
---

## 📱 APPROVAL REQUIRED: LinkedIn Post

**Action:** Publish weekly business update to LinkedIn

**Scheduled:** Monday, Feb 10, 2026 at 9:00 AM (optimal engagement time)

---

## 📝 LinkedIn Post Preview

**Visibility:** Public  
**Hashtags:** #BusinessGrowth #ClientSuccess #Productivity #SmallBusiness

**Post Content:**
```
🚀 Week in Review: 3 client projects shipped, 1 new partnership, and valuable lessons learned!

This week we:
✅ Delivered Project Alpha ahead of schedule
✅ Welcomed Client B to our roster
✅ Improved our workflow efficiency by 20%

Key lesson: Clear communication = happy clients. When we doubled our update frequency, client satisfaction scores jumped significantly.

What's your #1 productivity tip for client work?

#BusinessGrowth #ClientSuccess #Productivity #SmallBusiness
```

**Character count:** 412 / 3,000  
**Hashtags:** 4 (optimal)  
**Emojis:** 2 (professional amount)  
**Call to action:** Yes (question for engagement)

---

## 📊 Content Analysis

**Tone:** Professional yet approachable ✓  
**Value provided:** Actionable insight (communication tip) ✓  
**Self-promotion level:** Low (focus on lessons, not bragging) ✓  
**Audience relevance:** High for potential clients + peers ✓

**Estimated Performance:**
- Expected reach: 500-1,000 impressions
- Expected engagement: 20-40 interactions
- Best posting time: Monday 9 AM (confirmed optimal)

---

## ✅ TO APPROVE

**Move this file to:** `AI_Employee_Vault/Approved/`

Post will be scheduled for Monday, Feb 10 at 9:00 AM.

---

## ❌ TO REJECT

**Move this file to:** `AI_Employee_Vault/Rejected/`

**Add feedback:**
```
Rejection reason: [Why rejecting]
Suggested edits: [What to change]
Reschedule for: [Alternative date/time]
```

---

## 📊 Impact Analysis

**If approved:**
- ✅ Maintains consistent posting schedule (Mon/Thu)
- ✅ Showcases recent wins for lead generation
- ✅ Provides value (communication tip) to audience
- ✅ Builds thought leadership

**If rejected:**
- ⚠️ Breaks posting consistency
- ⚠️ Misses Monday optimal posting time
- ✅ Can revise and reschedule

---

## 🔍 Brand Safety Check

- ✅ No controversial topics
- ✅ No client names mentioned (privacy)
- ✅ No exaggerated claims
- ✅ No sensitive business info
- ✅ Aligns with Company Handbook tone guidelines

---

## 🕐 Approval Deadline

**Expires:** 2026-02-09 9:00 AM

**Note:** Needs approval 24 hours before scheduled publish time to allow for any LinkedIn API delays.
```

---

## 4️⃣ APPROVED Folder

### Template 4: Approved Action (Auto-Generated)
**Filename:** Same as Pending_Approval file
**Location:** `AI_Employee_Vault/Approved/`

```markdown
---
type: approval_request
action_type: send_email
action_item_id: "EMAIL_msg_abc123_20260207_103000"
status: approved
approved_by: "human"
approved_at: "2026-02-07T11:00:00Z"
---

[Same content as Pending_Approval file]

---

## ✅ APPROVED

**Approved by:** Human  
**Approved at:** 2026-02-07 11:00 AM  
**Processing:** Orchestrator will execute within 10 seconds
```

---

## 5️⃣ DONE Templates

### Template 5.1: Completed Email Action
**Filename Pattern:** `DONE_email_{recipient}_{timestamp}.md`
**Location:** `AI_Employee_Vault/Done/`

```markdown
---
type: execution_record
action_type: send_email
original_action_id: "EMAIL_msg_abc123_20260207_103000"
executed_at: "2026-02-07T11:00:15Z"
executor: "email_mcp"
result: success
approval_chain:
  - requested_at: "2026-02-07T10:40:00Z"
  - approved_by: "human"
  - approved_at: "2026-02-07T11:00:00Z"
  - executed_at: "2026-02-07T11:00:15Z"
---

## ✅ EXECUTION COMPLETE: Email Sent

**Action:** Project update email to client@example.com  
**Status:** ✅ SUCCESS  
**Executed:** 2026-02-07 11:00:15 AM (15 seconds after approval)

---

## 📧 Email Details

**To:** client@example.com  
**Subject:** Project Alpha Update - 85% Complete, On Track  
**Gmail Message ID:** <abc123xyz@mail.gmail.com>  
**Sent via:** Gmail API  
**Thread ID:** thread_789456  

---

## ✅ Confirmation Details

**Gmail API Response:**
```json
{
  "id": "18d4f1b2c3a5e789",
  "threadId": "18d4f1b2c3a5e789",
  "labelIds": ["SENT"],
  "timestamp": "2026-02-07T11:00:15Z"
}
```

**Delivery status:** Sent successfully ✓  
**Retry attempts:** 0 (succeeded on first attempt)

---

## 📊 Audit Trail

1. **2026-02-07 10:30** - Email received from client
2. **2026-02-07 10:35** - Action item created in Needs_Action
3. **2026-02-07 10:38** - Plan created
4. **2026-02-07 10:40** - Approval requested
5. **2026-02-07 11:00** - Approved by human
6. **2026-02-07 11:00:15** - Email sent via Gmail API ✓

**Total time:** 30 minutes (well within 24-hour target)

---

## 📈 Impact

- ✅ Client satisfied (got update before meeting)
- ✅ 24-hour response commitment met
- ✅ Professional communication maintained
- ✅ No errors or issues

---

## 🔒 Security & Compliance

**Credentials used:** Gmail OAuth token (sanitized in logs)  
**Sensitive data:** None disclosed  
**Audit log entry:** Created at `/Logs/2026-02-07.jsonl` line 42

---

## Next Steps

- [x] Email sent successfully
- [x] Moved to Done folder
- [x] Audit log updated
- [ ] Monitor for client reply (manual)
```

---

### Template 5.2: Completed WhatsApp Action
**Filename Pattern:** `DONE_whatsapp_{recipient}_{timestamp}.md`
**Location:** `AI_Employee_Vault/Done/`

```markdown
---
type: execution_record
action_type: send_whatsapp
original_action_id: "WHATSAPP_SM87c9c4_20260207_111500"
executed_at: "2026-02-07T11:26:30Z"
executor: "browser_mcp"
result: success
delivery_method: "twilio_api"
---

## ✅ EXECUTION COMPLETE: WhatsApp Message + Invoice Sent

**Action:** Invoice sent to Client A via WhatsApp  
**Status:** ✅ SUCCESS  
**Executed:** 2026-02-07 11:26:30 AM

---

## 💬 WhatsApp Details

**To:** whatsapp:+14155238886 (Client A)  
**Twilio Message SID:** SMa1b2c3d4e5f6g7h8i9j0  
**Status:** delivered  
**Attachment:** 2026-01_Client_A.pdf (245 KB) ✓

---

## ✅ Twilio API Response

```json
{
  "sid": "SMa1b2c3d4e5f6g7h8i9j0",
  "status": "sent",
  "to": "whatsapp:+14155238886",
  "from": "whatsapp:+14356107997",
  "date_sent": "2026-02-07T11:26:30Z",
  "num_media": "1",
  "price": "-0.005",
  "price_unit": "USD"
}
```

**Delivery status:** ✅ Delivered  
**Media delivered:** ✅ Invoice PDF attached  
**Cost:** $0.005

---

## 📊 Audit Trail

1. **2026-02-07 11:15** - WhatsApp message received (URGENT)
2. **2026-02-07 11:18** - Action item created
3. **2026-02-07 11:22** - Plan created
4. **2026-02-07 11:25** - Approval requested
5. **2026-02-07 11:26** - Approved by human
6. **2026-02-07 11:26:30** - Message sent via Twilio ✓

**Total time:** 11 minutes (well within 2-hour urgent target)

---

## 📈 Impact

- ✅ Client got invoice for accounting deadline
- ✅ 2-hour urgent response met (11 minutes actual)
- ✅ Professional delivery via preferred channel
- ✅ Invoice delivered securely

---

## 🔒 Security & Compliance

**Credentials used:** Twilio Auth Token (sanitized)  
**Financial data:** Invoice #2026-001 ($2,450.00)  
**Recipient verified:** ✅ Existing client  
**Audit log:** `/Logs/2026-02-07.jsonl` line 58

---

## Follow-up Actions

- [x] Message delivered
- [x] Invoice sent
- [x] Moved to Done
- [ ] Payment follow-up reminder (set for Feb 12)
```

---

## 6️⃣ FAILED Templates

### Template 6: Failed Action with Retry Details
**Filename Pattern:** `FAILED_{action_type}_{timestamp}.md`
**Location:** `AI_Employee_Vault/Failed/`

```markdown
---
type: execution_record
action_type: send_email
original_action_id: "EMAIL_msg_xyz789_20260207_120000"
first_attempt: "2026-02-07T12:05:00Z"
final_attempt: "2026-02-07T14:05:30Z"
executor: "email_mcp"
result: permanent_failure
retry_count: 3
status: failed
---

## ❌ EXECUTION FAILED: Email Send

**Action:** Email to newclient@example.com  
**Status:** ❌ PERMANENT FAILURE (after 3 retries)  
**Failed at:** 2026-02-07 2:05 PM

---

## 📧 Attempted Email

**To:** newclient@example.com  
**Subject:** Introduction and Welcome  
**Attempted via:** Gmail API + SMTP fallback

---

## ❌ Error Details

**Final error:**
```
SMTPServerDisconnected: Connection unexpectedly closed: 
[Errno 104] Connection reset by peer
```

**Root cause:** Gmail API returned 401 Unauthorized, SMTP fallback failed due to network timeout

---

## 🔄 Retry History

### Attempt 1: 2026-02-07 12:05:00 PM
- **Method:** Gmail API
- **Result:** FAIL
- **Error:** `401 Unauthorized - Token expired`
- **Next retry:** Immediate (Attempt 2)

### Attempt 2: 2026-02-07 12:05:05 PM
- **Method:** Gmail API (after token refresh)
- **Result:** FAIL
- **Error:** `500 Internal Server Error - Backend error`
- **Next retry:** 25 seconds (Attempt 3)

### Attempt 3: 2026-02-07 14:05:30 PM (2 hours later)
- **Method:** SMTP fallback
- **Result:** FAIL
- **Error:** `Connection reset by peer`
- **Next retry:** None (max retries exceeded)

---

## 🔍 Diagnosis

**Likely issue:** Gmail API service disruption + network instability

**Evidence:**
- Token refresh succeeded but API still returned 500
- SMTP backup also failed (network issue)
- Other emails in queue also failing

---

## ✅ Recommended Actions

**Immediate:**
1. Check Gmail API status: https://status.cloud.google.com
2. Verify network connectivity
3. Test email sending manually

**For this email:**
1. Retry manually when service restored
2. Consider alternative email service temporarily
3. Inform client of delay if time-sensitive

**System-level:**
1. Add Gmail API health monitoring
2. Implement better fallback strategy
3. Alert human for repeated failures

---

## 📊 Impact

**Business impact:**
- ❌ Welcome email not sent to new client
- ⚠️ May appear unprofessional if client waiting
- ⚠️ Time-sensitive: Client onboarding delayed

**User action required:**
- Review this failure
- Decide: Retry now, wait for service, or send manually

---

## 🔒 Audit Trail

All retry attempts logged to:
`/Logs/2026-02-07.jsonl` lines 102-110

---

## Manual Intervention Required

**Move to Needs_Action if you want to retry later**  
**Or:** Send email manually and archive this file
```

---

## 🤖 CLAUDE PROMPTS FOR WORKFLOW

### PROMPT 1: Process Needs_Action Items

```
I need you to process action items in my AI Employee vault.

CONTEXT:
- Location: AI_Employee_Vault/Needs_Action/
- Files are created by watchers (gmail, whatsapp, linkedin)
- Each file has frontmatter with metadata and suggested actions

YOUR TASK:
1. Read all .md files in Needs_Action/
2. For each file:
   a. Analyze the request and context
   b. Check Company_Handbook.md for relevant rules
   c. Create a detailed PLAN using template from SILVER_TIER_TEMPLATES
   d. Save plan to Plans/ folder
   e. Create APPROVAL REQUEST using template
   f. Save to Pending_Approval/ folder
   g. Move original file to archive or mark as processed

TEMPLATES TO USE:
- For Plans: Use "Template 2.x" from SILVER_TIER_TEMPLATES
- For Approval Requests: Use "Template 3.x" from SILVER_TIER_TEMPLATES

RULES:
- All external actions (emails, messages, posts) require approval
- Plans must reference Company_Handbook rules
- Approval requests must have clear preview of what will be sent
- Set appropriate expiration times (24hr default, 2hr for urgent)

Please process all items in Needs_Action/ now.
```

---

### PROMPT 2: Generate LinkedIn Post

```
Create a LinkedIn post for Monday's scheduled business update.

CONTEXT:
- Day: Monday (per Company_Handbook.md posting schedule)
- Purpose: Business development and lead generation
- Audience: Potential clients + professional peers
- Tone: Professional but approachable

YOUR TASK:
1. Review completed tasks in Done/ folder from last week
2. Check Dashboard.md for business metrics
3. Create LinkedIn post using "Template 1.3" format
4. Save to Needs_Action/LINKEDIN_scheduled_post_[date].md

POST REQUIREMENTS:
- 250-500 characters (concise)
- Include 1-2 emojis (professional)
- Share actionable insight or lesson learned
- Include 3-5 relevant hashtags
- End with engagement question
- No client names (privacy)
- Focus on value, not bragging

After creating the post in Needs_Action/, process it through the approval workflow (create Plan and Approval Request).
```

---

### PROMPT 3: Create Email Response

```
Draft a professional email response to the client request in Needs_Action.

CONTEXT:
- File: Needs_Action/EMAIL_[messageID].md
- This is a response to a client inquiry
- Must follow Company_Handbook.md tone guidelines

YOUR TASK:
1. Read the email action item
2. Understand what client is asking for
3. Gather necessary information from vault
4. Draft professional response using "Template 2.1" plan format
5. Create approval request with full email preview
6. Save to Pending_Approval/

EMAIL REQUIREMENTS:
- Professional but friendly tone
- Address all points client raised
- Include specific details (not vague)
- Offer next steps or follow-up
- Keep under 200 words unless complexity requires more
- Proofread for grammar/spelling

Follow Company Handbook rules:
- Always respond within 24 hours
- Include specific metrics when relevant
- Offer call/meeting when appropriate
- Sign with standard signature

Please draft the response and create approval request now.
```

---

### PROMPT 4: Daily Dashboard Update

```
Update the Dashboard.md with current system status.

CONTEXT:
- Location: AI_Employee_Vault/Dashboard.md
- Should reflect current state of all workflows
- Updated daily (run this prompt every morning)

YOUR TASK:
1. Count pending items in each folder:
   - Needs_Action/ (how many waiting)
   - Pending_Approval/ (how many need human review)
   - Approved/ (how many being processed)

2. Summarize recent activity from Done/:
   - Emails sent today
   - WhatsApp messages sent today
   - LinkedIn posts published
   - Total actions completed this week

3. Check for urgent items:
   - Expiring approvals (< 2 hours remaining)
   - Failed actions needing attention
   - Overdue responses

4. Update health metrics:
   - Gmail watcher status
   - WhatsApp watcher status
   - All MCP servers running?
   - Orchestrator active?

5. Provide recommendations:
   - What needs immediate attention?
   - Any bottlenecks?
   - Suggested priorities for today

DASHBOARD FORMAT:
```markdown
# AI Employee Dashboard
**Last Updated:** [timestamp]

## 🎯 Pending Actions
- Needs Action: X items
- Pending Approval: Y items (Z urgent)
- In Progress: N items

## ✅ Recent Activity
**Today:**
- Emails sent: X
- Messages sent: Y
- Posts published: Z

**This Week:**
- Total actions: XX
- Success rate: YY%

## ⚠️ Attention Required
[List urgent items]

## 📊 System Health
- ✅ Gmail watcher: Active
- ✅ WhatsApp watcher: Active
- ✅ Orchestrator: Running

## 💡 Recommendations
[Priority actions for today]
```

Please update Dashboard.md now.
```

---

### PROMPT 5: Audit Log Review

```
Review today's audit logs and create a summary report.

CONTEXT:
- Audit logs: AI_Employee_Vault/Logs/[TODAY].jsonl
- Each line is a JSON entry for one action
- Want to understand what happened today

YOUR TASK:
1. Read today's audit log file
2. Categorize all actions by type:
   - Emails sent
   - WhatsApp messages
   - LinkedIn posts
   - Failed actions

3. Calculate metrics:
   - Total actions attempted
   - Success rate (%)
   - Average approval time
   - Failed actions and reasons

4. Identify patterns:
   - Most common action type
   - Peak activity times
   - Frequent failures (if any)

5. Create summary report:
   - Save to: AI_Employee_Vault/Reports/Daily_[DATE].md
   - Include recommendations for improvements

REPORT FORMAT:
```markdown
# Daily Activity Report - [DATE]

## Summary
- Total actions: XX
- Successful: YY (ZZ%)
- Failed: N

## Breakdown by Type
- Emails: X (Y successful)
- WhatsApp: X (Y successful)
- LinkedIn: X (Y successful)

## Performance Metrics
- Average approval time: X minutes
- Average execution time: Y seconds
- Success rate: Z%

## Issues Encountered
[List any failures and reasons]

## Recommendations
[Suggestions for improvement]
```

Please generate today's report.
```

---

### PROMPT 6: Create Approval Request from Plan

```
Convert the plan in Plans/ folder into an approval request.

CONTEXT:
- Plan file: Plans/PLAN_[action]_[id].md
- Need to create approval request for human review
- Use appropriate template based on action type

YOUR TASK:
1. Read the plan file
2. Extract key details:
   - What action is being requested
   - Who is the recipient
   - What will be sent/posted
   - Why this is recommended

3. Create approval request using correct template:
   - Email → Template 3.1
   - WhatsApp → Template 3.2
   - LinkedIn → Template 3.3

4. Include in approval request:
   - Clear preview of what will be sent
   - Impact analysis (what happens if approved/rejected)
   - Verification checklist
   - Expiration time
   - Clear instructions for approving/rejecting

5. Save to: Pending_Approval/APPROVAL_[type]_[details]_[timestamp].md

Make the approval request as clear as possible so I can make quick decision (under 30 seconds review time).
```

---

## 📊 Complete Workflow Example

Here's how everything connects:

```
1. GMAIL WATCHER
   └─> Creates: Needs_Action/EMAIL_msg123.md (Template 1.1)

2. CLAUDE PROCESSES (Prompt 1)
   └─> Creates: Plans/PLAN_email_msg123.md (Template 2.1)
   └─> Creates: Pending_Approval/APPROVAL_email_msg123.md (Template 3.1)

3. HUMAN REVIEWS
   └─> Moves: Pending_Approval/APPROVAL_email_msg123.md → Approved/

4. ORCHESTRATOR EXECUTES
   └─> Calls: email_mcp.py
   └─> Creates: Done/DONE_email_msg123.md (Template 5.1)
   └─> Logs to: Logs/2026-02-07.jsonl

5. CLAUDE UPDATES (Prompt 4)
   └─> Updates: Dashboard.md with stats
```

---

## 🎯 Quick Start Commands

```bash
# Process all pending items
claude --prompt "$(cat PROMPT_1_Process_Needs_Action.txt)"

# Generate LinkedIn post
claude --prompt "$(cat PROMPT_2_LinkedIn_Post.txt)"

# Update dashboard
claude --prompt "$(cat PROMPT_4_Dashboard_Update.txt)"

# Daily audit
claude --prompt "$(cat PROMPT_5_Audit_Review.txt)"
```

---

## ✅ Silver Tier Completion Checklist

With these templates, you have:

- ✅ Complete workflow documentation
- ✅ Templates for all folder types
- ✅ Claude prompts for automation
- ✅ End-to-end process flow
- ✅ Human-in-the-loop approval system
- ✅ Audit trail templates
- ✅ Error handling templates

**Ready to submit for Silver Tier!** 🚀