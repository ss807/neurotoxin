Here is the comprehensive **Product Requirement Document (PRD)** for Neurotonin (Phase 1). This document is designed to be handed directly to a development team (Frontend + Backend) and UI Designers.

It incorporates Dr. Shivam Sehgal’s specific credentials  and the "Ghost Mode" privacy architecture.

---

# Product Requirement Document: Neurotonin (Phase 1)

**Project Name:** Neurotonin Neuropsychiatry – "The Digital Sanctuary"
**Version:** 1.0 (Phase 1 Launch)
**Primary Stakeholder:** Dr. Shivam Sehgal (MBBS, USMLE Qualified, Researcher)
**Target Platform:** Web (Mobile-First Responsive)
**Tech Stack:** Next.js (Frontend) + Django Rest Framework (Backend)

---

## 1. Executive Summary

**Vision:** To build a high-trust, low-friction digital clinic that allows patients to seek mental healthcare with optional anonymity ("Ghost Mode").
**Core Problem:** Patients fear stigma and lengthy sign-up processes.
**Solution:** A "No-Login" booking architecture where identity is optional. High-urgency patients can pay for priority access, while explorers can join a free waitlist.


**Authority Anchor:** The platform leverages Dr. Sehgal's unique dual-background in **Critical Care/Cardiology** and **Neuroscience Research**  to offer a "Whole-Body" approach to mental health.

---

## 2. Design System & Brand Identity

### A. Core Philosophy

* **Vibe:** "Clinical Sanctuary." Sterile enough to be medical, warm enough to be therapeutic.
* **Mobile Experience:** Linear, slide-down interactions. **No Popups.**

### B. Color Palette

| Color Name | Hex Code | Usage | Psychology |
| --- | --- | --- | --- |
| **Deep Teal** | `#005F73` | Headers, Primary Text | Medical Authority, Stability |
| **Sage Green** | `#94D2BD` | Backgrounds, Success States | Healing, Nature, Calm |
| **Muted Coral** | `#EE9B00` | CTAs, Priority Tags | Action, Warmth (Not Alarmist) |
| **Ghost Purple** | `#9D4EDD` | Ghost Mode Toggles | Mystery, Privacy, Digital |
| **Off-White** | `#FDFDFC` | Main Background | Reduces Eye Strain |

### C. Typography

* **Headings:** *Merriweather* (Serif) – Implies "Research Journal" authority.
* **Body:** *Lato* or *Inter* (Sans-Serif) – Maximum readability on mobile.

---

## 3. Page 1: The Landing Page (Trust & Funnel)

**Goal:** Establish Dr. Sehgal's authority and funnel users to either "Triage" (Quiz) or "Direct Booking."

### Section 3.1: The "Smart" Navbar

* **Logo:** Text-based "Neurotonin."
* **Right Action:**
* **Text Link:** "How Ghost Mode Works."
* **Button:** "Book Consultation" (Anchors to Booking Page).



### Section 3.2: Hero Section (The Hook)

* **Headline:** "Expert Mental Healthcare. With or Without Your Name."
* **Sub-headline:** "Consult **Dr. Shivam Sehgal** (USMLE Qualified). Create a full profile for long-term care, or use **Ghost Mode** for total anonymity."
* **Primary CTA (Coral):** "Check My Symptoms (Triage)"
* **Secondary Link (Underlined):** "<u>Skip to Calendar (Direct Booking)</u>"
* **Visual:** Dr. Sehgal’s video bubble floating over a "Privacy Toggle" illustration.

### Section 3.3: Trust & Authority Strip (Resume Data)

* *Requirement:* Display these exact badges to validate expertise:
1. 
**"USMLE Step 1 Qualified"** – International Standard of Care.


2. 
**"ACLS & Critical Care Certified"** – Safety First Protocol.


3. 
**"Ex-Resident: Safdarjung Hospital"** – Cardiology & CTVS Dept Experience.





### Section 3.4: "Why Us" (The Clinical Differentiator)

* **Card A: "The Whole-Body Approach"**
* 
*Copy:* "We check vitals (BP, Heart Rate) to rule out physical causes of anxiety, leveraging Dr. Sehgal's background in **Cardiology & Critical Care**." 




* **Card B: "Research-Backed Science"**
* 
*Copy:* "Treatments aligned with the latest neuroscience. Dr. Sehgal is a published author in **NeuroQuantology**, focusing on consciousness." 





### Section 3.5: The Triage Widget (Preview)

* A floating card asking: *"Not sure if you need help? Take the 2-minute clinical analysis."*

---

## 4. Page 2: The Booking Page (Mobile Linear Flow)

**Goal:** Secure the booking in <60 seconds.
**Constraint:** No Modals. No Popups. Progressive Vertical Expansion.

### Section 4.1: Sticky Header

* **Left:** Back Arrow `<` (Returns to Home).
* **Center:** "Schedule Appointment."
* **Right:** Lock Icon 🔒 (SSL Secured).

### Section 4.2: Doctor Profile Block (Static)

* **Image:** Dr. Sehgal (Professional Headshot).
* 
**Text:** "Dr. Shivam Sehgal | USMLE Qualified | ACLS Certified." 


* **Status:** "🟢 Accepting Patients."

### Section 4.3: The "Privacy Toggle" (Step 1)

* **UI:** A large Segmented Control Switch.
* **Option A: "Verified Patient" (Teal Active)**
* *Input:* Shows "Mobile Number" field.
* *Benefit:* "Get SMS/WhatsApp Reminders."


* **Option B: "Ghost Mode" (Purple Active)**
* *Input:* Shows "Pseudonym / Display Name" field.
* *Warning:* "You will receive a unique Access Link. Do not lose it."



### Section 4.4: The "Urgency Filter" (Step 2)

* **UI:** Two Vertical Selectable Cards.
* **Card A: "⚡ Priority Access" (Recommended)**
* *Style:* White with **Coral Border**.
* *Details:* "Urgent / High Anxiety. Guaranteed slot within 24hrs."
* *Price:* **₹49** (Booking Fee).


* **Card B: "Standard Discovery"**
* *Style:* Grey / Muted.
* *Details:* "Exploratory Call. Waitlist (4-5 days)."
* *Price:* **Free**.



### Section 4.5: The Calendar (Step 3)

* **Logic:**
* If *Priority* selected  Fetch API for `Today` & `Tomorrow` slots.
* If *Standard* selected  Fetch API for `Today + 4 Days`.


* **Mobile UI:**
* **Date Strip:** Horizontal scrolling circles (`Mon 12`, `Tue 13`).
* **Time Grid:** 3-Column Grid of pills (`10:00 AM`, `02:00 PM`).
* *Interaction:* Tapping a time updates the Footer state.



### Section 4.6: Sticky Footer

* **Left:** "Total: ₹49" (Dynamic).
* **Right:** Button **"Secure Slot ->"**
* *State:* Disabled (Grey) until Time is picked. Active (Coral) after selection.



---

## 5. Page 3: The "Magic Status" Page (Post-Booking)

**Goal:** Data Capture & Appointment Management.
**URL:** `domain.com/access/[UUID]`

### Section 5.1: The "Digital Ticket"

* **Header:** "Confirmed | [Date] @ [Time]"
* **Patient Name:** Shows Pseudonym or Real Name.

### Section 5.2: The "Clinical Pre-Check" (Data Capture)

* *Note:* This unlocks *after* booking to reduce friction.
* **Header:** "Dr. Sehgal requests your Vitals."
* 
**Reasoning:** "To rule out cardiac causes of anxiety." 


* **Inputs:**
* Blood Pressure (Sys/Dia).
* Heart Rate.
* "Chief Complaint" (Tags: Panic, Insomnia, Focus).



### Section 5.3: The Video Room

* **State:** Locked 🔒.
* **Unlock Condition:** `Time >= Slot_Time - 10 mins`.
* **Technology:** Embedded Daily.co / Twilio frame.

---

## 6. Technical Specifications

### A. Backend: Django Rest Framework (DRF)

**Database Schema (PostgreSQL):**

```python
class Booking(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    privacy_mode = models.CharField(choices=[('GHOST', 'Ghost'), ('VERIFIED', 'Verified')])
    display_name = models.CharField(max_length=50) # Pseudonym or Real Name
    phone_hash = models.CharField(max_length=128, null=True, blank=True)
    
    slot_start = models.DateTimeField()
    slot_type = models.CharField(choices=[('PRIORITY', 'Priority'), ('FREE', 'Free')])
    payment_status = models.BooleanField(default=False)
    
    # Clinical Data (Added post-booking)
    triage_score = models.IntegerField(null=True)
    vitals_bp_systolic = models.IntegerField(null=True)
    vitals_heart_rate = models.IntegerField(null=True)

    created_at = models.DateTimeField(auto_now_add=True)

```

**API Endpoints:**

1. `GET /api/v1/slots/?type=priority`
* Returns availability for Today/Tomorrow.


2. `GET /api/v1/slots/?type=free`
* Returns availability starting `Now() + 4 days`.


3. `POST /api/v1/bookings/create/`
* Input: `{ "privacy_mode": "GHOST", "display_name": "Batman", "slot_id": "..." }`
* Output: `{ "access_token": "uuid-string", "payment_link": "razorpay..." }`



### B. Frontend: Next.js (App Router)

* **State Management:** `Zustand` store for `bookingFlow` (tracks privacy choice & urgency selection).
* **Animations:** `Framer Motion` for the Step 1  Step 2 slide-down effect.
* **Data Fetching:** `TanStack Query` to keep slot availability distinct for Free vs Paid users.

---

## 7. Compliance & Privacy

1. **Ghost Mode Protocol:** No PII (Personally Identifiable Information) is sent to the Payment Gateway. The `Booking UUID` is passed as the reference ID.
2. **Disclaimer:** "Services provided by a Registered Medical Officer (MBBS). Not for emergency suicide prevention."
3. **Data Storage:** Vitals are stored encrypted, accessible only via the Doctor's Admin Panel.