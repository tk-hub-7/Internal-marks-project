/**
 * Google Apps Script — Student Registration Webhook
 * ===================================================
 * HOW TO USE:
 *  1. Open your Google Form → Extensions → Apps Script
 *  2. Replace all existing code with this script
 *  3. Update WEBHOOK_URL and WEBHOOK_SECRET below
 *  4. Click Save (💾)
 *  5. Go to Triggers (⏰) → + Add Trigger:
 *       Function:    onFormSubmit
 *       Event type:  On form submit
 *  6. Authorise the script when prompted
 *
 * Every time a student submits the form, this script will
 * automatically send their details to your Flask app.
 */

// ─────────────────────────────────────────────
// UPDATE THESE TWO VALUES:
// ─────────────────────────────────────────────

// Your ngrok public URL (no trailing slash)
// Get it from ngrok_url.txt after running start_ngrok.bat
var WEBHOOK_URL = "https://YOUR-NGROK-URL.ngrok-free.app/students/google-form-webhook";

// Must match WEBHOOK_SECRET in your .env file
var WEBHOOK_SECRET = "gform-webhook-secret-2024";

// ─────────────────────────────────────────────
// FIELD NAME MAPPING
// Change these to match your actual Google Form question titles exactly.
// ─────────────────────────────────────────────
var FIELD_MAP = {
  name:        "Name",          // Question title for student name
  roll_number: "Roll Number",   // Question title for roll number
  semester:    "Semester",      // Question title for semester
  branch:      "Branch",        // Question title for branch
  mobile:      "Mobile Number", // Question title for mobile (optional)
  email:       "Email"          // Question title for email   (optional)
};

// ─────────────────────────────────────────────
// MAIN FUNCTION — triggered on every form submit
// ─────────────────────────────────────────────
function onFormSubmit(e) {
  try {
    var responses = e.response.getItemResponses();

    // Build a lookup: question title → answer
    var answers = {};
    responses.forEach(function(r) {
      answers[r.getItem().getTitle()] = r.getResponse();
    });

    // Map answers to our expected field names
    var payload = {
      name:        (answers[FIELD_MAP.name]        || "").toString().trim(),
      roll_number: (answers[FIELD_MAP.roll_number] || "").toString().trim(),
      semester:    (answers[FIELD_MAP.semester]    || "").toString().trim(),
      branch:      (answers[FIELD_MAP.branch]      || "").toString().trim(),
      mobile:      (answers[FIELD_MAP.mobile]      || "").toString().trim(),
      email:       (answers[FIELD_MAP.email]       || "").toString().trim()
    };

    Logger.log("Sending payload: " + JSON.stringify(payload));

    // POST to Flask webhook
    var options = {
      method:      "post",
      contentType: "application/json",
      payload:     JSON.stringify(payload),
      headers:     { "X-Webhook-Secret": WEBHOOK_SECRET },
      muteHttpExceptions: true
    };

    var response = UrlFetchApp.fetch(WEBHOOK_URL, options);
    var code     = response.getResponseCode();
    var body     = response.getContentText();

    Logger.log("Response " + code + ": " + body);

    if (code !== 200) {
      console.error("Webhook failed (" + code + "): " + body);
    }

  } catch (err) {
    console.error("onFormSubmit error: " + err.toString());
  }
}

/**
 * TEST FUNCTION
 * Run this manually from the Apps Script editor to verify your
 * WEBHOOK_URL and WEBHOOK_SECRET are correct without submitting
 * a real form response.
 */
function testWebhook() {
  var testPayload = {
    name:        "Test Student",
    roll_number: "TEST001",
    semester:    "3-1",
    branch:      "CSE",
    mobile:      "9999999999",
    email:       "test@example.com"
  };

  var options = {
    method:      "post",
    contentType: "application/json",
    payload:     JSON.stringify(testPayload),
    headers:     { "X-Webhook-Secret": WEBHOOK_SECRET },
    muteHttpExceptions: true
  };

  var response = UrlFetchApp.fetch(WEBHOOK_URL, options);
  Logger.log("Test response " + response.getResponseCode() + ": " + response.getContentText());
}
