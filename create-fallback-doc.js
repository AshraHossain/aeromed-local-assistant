const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, AlignmentType, 
        BorderStyle, WidthType, ShadingType, HeadingLevel, PageBreak, ExternalHyperlink } = require('docx');
const fs = require('fs');

const border = { style: BorderStyle.SINGLE, size: 6, color: "CCCCCC" };
const borders = { top: border, bottom: border, left: border, right: border };

const doc = new Document({
  styles: {
    default: {
      document: { run: { font: "Arial", size: 22 } }
    },
    paragraphStyles: [
      {
        id: "Heading1",
        name: "Heading 1",
        basedOn: "Normal",
        next: "Normal",
        quickFormat: true,
        run: { size: 32, bold: true, font: "Arial" },
        paragraph: { spacing: { before: 240, after: 120 }, outlineLevel: 0 }
      },
      {
        id: "Heading2",
        name: "Heading 2",
        basedOn: "Normal",
        next: "Normal",
        quickFormat: true,
        run: { size: 28, bold: true, font: "Arial", color: "1F4E78" },
        paragraph: { spacing: { before: 200, after: 100 }, outlineLevel: 1 }
      },
      {
        id: "Heading3",
        name: "Heading 3",
        basedOn: "Normal",
        next: "Normal",
        quickFormat: true,
        run: { size: 24, bold: true, font: "Arial", color: "1F4E78" },
        paragraph: { spacing: { before: 160, after: 80 }, outlineLevel: 2 }
      }
    ]
  },
  numbering: {
    config: [
      {
        reference: "bullets",
        levels: [
          { level: 0, format: "bullet", text: "•", alignment: AlignmentType.LEFT,
            style: { paragraph: { indent: { left: 720, hanging: 360 } } } },
          { level: 1, format: "bullet", text: "◦", alignment: AlignmentType.LEFT,
            style: { paragraph: { indent: { left: 1440, hanging: 360 } } } }
        ]
      },
      {
        reference: "numbers",
        levels: [
          { level: 0, format: "decimal", text: "%1.", alignment: AlignmentType.LEFT,
            style: { paragraph: { indent: { left: 720, hanging: 360 } } } }
        ]
      }
    ]
  },
  sections: [{
    properties: {
      page: {
        margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 }
      }
    },
    children: [
      // Title
      new Paragraph({
        children: [new TextRun({ text: "Real-Time Multimodal Voice Assistant", bold: true, size: 32 })],
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun({ text: "Fallback Logic Design & Implementation", bold: true, size: 28, color: "1F4E78" })],
        spacing: { after: 120 }
      }),
      new Paragraph({
        children: [new TextRun({ text: "Document for handling errors and graceful degradation", italic: true })],
        spacing: { after: 240 }
      }),

      // Executive Summary
      new Paragraph({
        heading: HeadingLevel.HEADING_1,
        children: [new TextRun("Executive Summary")]
      }),
      new Paragraph({
        children: [new TextRun("This document outlines the fallback logic for a real-time multimodal voice assistant. The system operates across four degradation tiers, with each tier providing reduced but functional service when higher tiers fail.")]
      }),
      new Paragraph({
        children: [new TextRun("Key principles:")],
        spacing: { before: 120, after: 80 }
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("User always gets a response, even if it's degraded")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Circuit breakers prevent cascading failures")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Timeouts are aggressive to meet latency budgets")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("All state transitions are logged for observability")],
        spacing: { after: 240 }
      }),

      // Fallback Tiers
      new Paragraph({
        heading: HeadingLevel.HEADING_1,
        children: [new TextRun("Fallback Tiers")]
      }),

      new Paragraph({
        heading: HeadingLevel.HEADING_2,
        children: [new TextRun("Tier 1: Full Pipeline (Healthy State)")]
      }),
      new Paragraph({
        children: [new TextRun("User Audio")]
      }),
      new Paragraph({
        numbering: { reference: "arrows", level: 0 },
        children: [new TextRun("ASR (Speech Recognition) → LLM (Language Model) → TTS (Text-to-Speech) → Speaker Output")]
      }),
      new Paragraph({
        children: [new TextRun("Expected latency: < 2 seconds (P99)")]
      }),
      new Paragraph({
        children: [new TextRun("Success condition: All three services respond within timeout windows")]
      }),
      new Paragraph({
        children: [new TextRun("Monitoring: Track P50, P95, P99 latencies for each component")]
      }),
      new Paragraph({ children: [new TextRun("")], spacing: { after: 120 } }),

      new Paragraph({
        heading: HeadingLevel.HEADING_2,
        children: [new TextRun("Tier 2: Cached Responses")]
      }),
      new Paragraph({
        children: [new TextRun("Triggered when: LLM service fails or times out")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("ASR completes successfully")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("LLM fails to respond (timeout > 15s or error)")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("System retrieves pre-computed response based on ASR output (intent matching)")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Response sent via TTS")]
      }),
      new Paragraph({
        children: [new TextRun("Examples: "), new TextRun({ text: "\"I didn't understand. Please try again.\"", italic: true }), new TextRun(", "), new TextRun({ text: "\"Sorry, I'm having trouble. Let me help with something simple.\"", italic: true })],
        spacing: { before: 80 }
      }),
      new Paragraph({ children: [new TextRun("")], spacing: { after: 120 } }),

      new Paragraph({
        heading: HeadingLevel.HEADING_2,
        children: [new TextRun("Tier 3: Text-Only Fallback")]
      }),
      new Paragraph({
        children: [new TextRun("Triggered when: TTS service fails")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("ASR and LLM complete successfully (or use cache)")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("TTS synthesis fails (timeout > 5s or error)")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("System displays text response on screen (visual output)")]
      }),
      new Paragraph({
        children: [new TextRun("User can read the response instead of hearing it")]
      }),
      new Paragraph({ children: [new TextRun("")], spacing: { after: 120 } }),

      new Paragraph({
        heading: HeadingLevel.HEADING_2,
        children: [new TextRun("Tier 4: Silence + Retry")]
      }),
      new Paragraph({
        children: [new TextRun("Triggered when: Complete pipeline failure")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("ASR fails to transcribe speech")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("No cached response available (new or uncommon query)")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Action: Brief silence (500ms audio cue), then prompt for retry")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Auto-retry logic: 3 retries before escalating to support")]
      }),
      new Paragraph({ children: [new TextRun("")], spacing: { after: 240 } }),

      // Error Detection
      new Paragraph({
        heading: HeadingLevel.HEADING_1,
        children: [new TextRun("Error Detection & Triggers")]
      }),

      new Paragraph({
        heading: HeadingLevel.HEADING_2,
        children: [new TextRun("Timeout Configuration")]
      }),
      
      new Table({
        width: { size: 9360, type: WidthType.DXA },
        columnWidths: [2340, 2340, 2340, 2340],
        rows: [
          new TableRow({
            children: [
              new TableCell({ borders, width: { size: 2340, type: WidthType.DXA },
                shading: { fill: "1F4E78", type: ShadingType.CLEAR },
                children: [new Paragraph({ children: [new TextRun({ text: "Component", bold: true, color: "FFFFFF" })] })] }),
              new TableCell({ borders, width: { size: 2340, type: WidthType.DXA },
                shading: { fill: "1F4E78", type: ShadingType.CLEAR },
                children: [new Paragraph({ children: [new TextRun({ text: "Soft Timeout", bold: true, color: "FFFFFF" })] })] }),
              new TableCell({ borders, width: { size: 2340, type: WidthType.DXA },
                shading: { fill: "1F4E78", type: ShadingType.CLEAR },
                children: [new Paragraph({ children: [new TextRun({ text: "Hard Timeout", bold: true, color: "FFFFFF" })] })] }),
              new TableCell({ borders, width: { size: 2340, type: WidthType.DXA },
                shading: { fill: "1F4E78", type: ShadingType.CLEAR },
                children: [new Paragraph({ children: [new TextRun({ text: "Action", bold: true, color: "FFFFFF" })] })] })
            ]
          }),
          new TableRow({
            children: [
              new TableCell({ borders, width: { size: 2340, type: WidthType.DXA },
                children: [new Paragraph("ASR")] }),
              new TableCell({ borders, width: { size: 2340, type: WidthType.DXA },
                children: [new Paragraph("3s")] }),
              new TableCell({ borders, width: { size: 2340, type: WidthType.DXA },
                children: [new Paragraph("5s")] }),
              new TableCell({ borders, width: { size: 2340, type: WidthType.DXA },
                children: [new Paragraph("Retry, then cache")] })
            ]
          }),
          new TableRow({
            children: [
              new TableCell({ borders, width: { size: 2340, type: WidthType.DXA },
                children: [new Paragraph("LLM")] }),
              new TableCell({ borders, width: { size: 2340, type: WidthType.DXA },
                children: [new Paragraph("8s")] }),
              new TableCell({ borders, width: { size: 2340, type: WidthType.DXA },
                children: [new Paragraph("15s")] }),
              new TableCell({ borders, width: { size: 2340, type: WidthType.DXA },
                children: [new Paragraph("Use cache")] })
            ]
          }),
          new TableRow({
            children: [
              new TableCell({ borders, width: { size: 2340, type: WidthType.DXA },
                children: [new Paragraph("TTS")] }),
              new TableCell({ borders, width: { size: 2340, type: WidthType.DXA },
                children: [new Paragraph("2s")] }),
              new TableCell({ borders, width: { size: 2340, type: WidthType.DXA },
                children: [new Paragraph("5s")] }),
              new TableCell({ borders, width: { size: 2340, type: WidthType.DXA },
                children: [new Paragraph("Show text")] })
            ]
          })
        ]
      }),
      new Paragraph({ children: [new TextRun("")], spacing: { after: 120 } }),
      new Paragraph({
        children: [new TextRun("Soft timeout: Begin logging degradation warning (trigger monitoring alert)")]
      }),
      new Paragraph({
        children: [new TextRun("Hard timeout: Activate fallback immediately")]
      }),
      new Paragraph({ children: [new TextRun("")], spacing: { after: 240 } }),

      new Paragraph({
        heading: HeadingLevel.HEADING_2,
        children: [new TextRun("Circuit Breaker Pattern")]
      }),
      new Paragraph({
        children: [new TextRun("A circuit breaker prevents repeated calls to failing services.")]
      }),
      new Paragraph({
        children: [new TextRun("States:")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun({ text: "CLOSED: ", bold: true }), new TextRun("Normal operation, requests flow through")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun({ text: "OPEN: ", bold: true }), new TextRun("Service is failing, requests are immediately rejected and fallback triggered")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun({ text: "HALF_OPEN: ", bold: true }), new TextRun("Testing if service recovered, allows limited requests")]
      }),
      new Paragraph({
        children: [new TextRun("Thresholds (per service):")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Failure count ≥ 3 → Open circuit")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Circuit stays open for 30 seconds")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("After 30s, enter HALF_OPEN (test 1 request)")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("If test succeeds → CLOSED; if fails → OPEN (reset 30s timer)")],
        spacing: { after: 240 }
      }),

      // State Management
      new Paragraph({
        heading: HeadingLevel.HEADING_1,
        children: [new TextRun("State Management")]
      }),
      new Paragraph({
        children: [new TextRun("The system maintains state for each request to track its path through the fallback tiers.")]
      }),
      new Paragraph({
        children: [new TextRun("Request State Object:")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("requestId: UUID for tracking")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("tier: Current tier (1-4)")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("startTime: Timestamp when request began")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("asrOutput: Transcribed text")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("llmOutput: Generated response")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("fallbackReason: Why we fell back (ASR_TIMEOUT, LLM_ERROR, TTS_FAILURE, etc.)")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("errorLog: Array of all errors encountered")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("latencies: Timing for each component (ASR, LLM, TTS)")]
      }),
      new Paragraph({ children: [new TextRun("")], spacing: { after: 240 } }),

      // Decision Tree
      new Paragraph({
        heading: HeadingLevel.HEADING_1,
        children: [new TextRun("Fallback Decision Tree")]
      }),
      new Paragraph({
        children: [new TextRun("Flow:")]
      }),
      new Paragraph({
        numbering: { reference: "numbers", level: 0 },
        children: [new TextRun("User speaks → ASR begins transcription")]
      }),
      new Paragraph({
        numbering: { reference: "numbers", level: 0 },
        children: [new TextRun("ASR timeout check:")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 1 },
        children: [new TextRun("Completes < 5s? → Continue to LLM")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 1 },
        children: [new TextRun("Hard timeout 5s? → Goto Tier 2 (cache)")]
      }),
      new Paragraph({
        numbering: { reference: "numbers", level: 0 },
        children: [new TextRun("LLM timeout check:")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 1 },
        children: [new TextRun("Completes < 15s? → Continue to TTS")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 1 },
        children: [new TextRun("Hard timeout 15s? → Goto Tier 2 (cache)")]
      }),
      new Paragraph({
        numbering: { reference: "numbers", level: 0 },
        children: [new TextRun("TTS timeout check:")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 1 },
        children: [new TextRun("Completes < 5s? → Play audio (Tier 1 success)")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 1 },
        children: [new TextRun("Hard timeout 5s? → Goto Tier 3 (text-only)")]
      }),
      new Paragraph({ children: [new TextRun("")], spacing: { after: 240 } }),

      // Pseudocode
      new Paragraph({
        heading: HeadingLevel.HEADING_1,
        children: [new TextRun("Pseudocode Implementation")]
      }),

      new Paragraph({
        heading: HeadingLevel.HEADING_2,
        children: [new TextRun("Main Request Handler")]
      }),
      new Paragraph({
        children: [new TextRun({ text: "function handleUserRequest(audioStream):\n  state = initializeRequestState()\n  state.startTime = now()\n  \n  // Tier 1: Full Pipeline\n  try:\n    asrResult = callASR(audioStream, timeout=5s)\n    state.asrOutput = asrResult.text\n    \n    llmResult = callLLM(asrResult.text, timeout=15s)\n    state.llmOutput = llmResult.text\n    \n    ttsResult = callTTS(llmResult.text, timeout=5s)\n    state.tier = 1\n    playAudio(ttsResult.audio)\n    return state\n    \n  catch timeout.ASR or error.ASR:\n    return fallbackToTier2(state, \"ASR_FAILED\")\n  catch timeout.LLM or error.LLM:\n    return fallbackToTier2(state, \"LLM_FAILED\")\n  catch timeout.TTS or error.TTS:\n    return fallbackToTier3(state, \"TTS_FAILED\")\n", italic: true, color: "4F4F4F" })],
        spacing: { after: 240 }
      }),

      new Paragraph({
        heading: HeadingLevel.HEADING_2,
        children: [new TextRun("Tier 2 Handler (Cache)")]
      }),
      new Paragraph({
        children: [new TextRun({ text: "function fallbackToTier2(state, reason):\n  state.tier = 2\n  state.fallbackReason = reason\n  \n  if not state.asrOutput:\n    // ASR failed, fall through to Tier 3\n    return fallbackToTier3(state, reason)\n  \n  // Intent matching on ASR output\n  intent = matchIntent(state.asrOutput)\n  cachedResponse = getCachedResponse(intent)\n  \n  if not cachedResponse:\n    return fallbackToTier3(state, \"NO_CACHE\")\n  \n  state.llmOutput = cachedResponse\n  \n  try:\n    ttsResult = callTTS(cachedResponse, timeout=5s)\n    playAudio(ttsResult.audio)\n  catch timeout or error:\n    return fallbackToTier3(state, \"TTS_FAILED\")\n  \n  return state\n", italic: true, color: "4F4F4F" })],
        spacing: { after: 240 }
      }),

      new Paragraph({
        heading: HeadingLevel.HEADING_2,
        children: [new TextRun("Tier 3 Handler (Text)")]
      }),
      new Paragraph({
        children: [new TextRun({ text: "function fallbackToTier3(state, reason):\n  state.tier = 3\n  state.fallbackReason = reason\n  \n  if state.llmOutput:\n    displayText(state.llmOutput)\n  else:\n    displayText(\"Sorry, I'm having trouble. Please try again.\")\n  \n  return state\n", italic: true, color: "4F4F4F" })],
        spacing: { after: 240 }
      }),

      new Paragraph({
        heading: HeadingLevel.HEADING_2,
        children: [new TextRun("Circuit Breaker")]
      }),
      new Paragraph({
        children: [new TextRun({ text: "class CircuitBreaker:\n  function __init__(name, threshold=3, timeout=30s):\n    self.name = name\n    self.state = CLOSED\n    self.failureCount = 0\n    self.threshold = threshold\n    self.timeout = timeout\n    self.lastFailureTime = null\n  \n  function call(service, request):\n    if self.state == OPEN:\n      if (now() - self.lastFailureTime) > self.timeout:\n        self.state = HALF_OPEN\n        self.failureCount = 0\n      else:\n        throw CircuitBreakerOpenException()\n    \n    try:\n      result = service(request)\n      if self.state == HALF_OPEN:\n        self.state = CLOSED\n        self.failureCount = 0\n      return result\n    \n    catch error:\n      self.failureCount += 1\n      self.lastFailureTime = now()\n      if self.failureCount >= self.threshold:\n        self.state = OPEN\n      throw error\n", italic: true, color: "4F4F4F" })],
        spacing: { after: 240 }
      }),

      // Observability
      new Paragraph({
        heading: HeadingLevel.HEADING_1,
        children: [new TextRun("Observability & Monitoring")]
      }),
      new Paragraph({
        children: [new TextRun("Log every fallback activation with:")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Request ID for tracing")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Tier activated and reason")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Component that failed")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Latencies for each component")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Timestamp and user ID")]
      }),
      new Paragraph({
        children: [new TextRun("Alerts:")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("If fallback rate > 5% → Critical alert")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("If circuit breaker open > 2 min → Critical alert")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("If P99 latency > 3s → Warning")]
      })
    ]
  }]
});

Packer.toBuffer(doc).then(buffer => {
  fs.writeFileSync("2026-05-22-realtime-multimodal-fallback-logic.docx", buffer);
  console.log("✓ Fallback logic document created");
});
