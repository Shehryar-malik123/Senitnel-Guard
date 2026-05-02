/**
 * Unit Tests for Threat Detection Engine
 */

class ThreatDetectionTests {
  static runAllTests() {
    console.log('=== Running Threat Detection Tests ===\n');
    
    this.testFeatureExtraction();
    this.testURLAnalysis();
    this.testEmailAnalysis();
    this.testRiskScoring();
    
    console.log('\n=== Tests Complete ===');
  }

  static testFeatureExtraction() {
    console.log('TEST: Feature Extraction');
    
    const url = 'https://example.com/page?id=123';
    const features = FeatureExtractor.extractURLFeatures(url);
    
    console.assert(features.url_length === url.length, 'URL length incorrect');
    console.assert(features.has_https === 1, 'HTTPS detection failed');
    console.assert(features.query_param_count > 0, 'Query parameter detection failed');
    
    console.log('✓ Feature extraction tests passed\n');
  }

  static testURLAnalysis() {
    console.log('TEST: URL Analysis');
    
    const engine = new ThreatDetectionEngine();
    
    // Safe URL
    const safeResult = engine.analyzeURL('https://www.google.com');
    console.assert(safeResult.prediction === 'Safe', `Expected Safe, got ${safeResult.prediction}`);
    
    // Suspicious URL
    const suspiciousResult = engine.analyzeURL('http://192.168.1.1/verify?account=123&verify=true');
    console.assert(suspiciousResult.prediction !== 'Error', 'URL analysis failed');
    
    console.log('✓ URL analysis tests passed\n');
  }

  static testEmailAnalysis() {
    console.log('TEST: Email Analysis');
    
    const engine = new ThreatDetectionEngine();
    
    // Safe email
    const safeEmail = 'Hello, please check the report attached. Thanks!';
    const safeResult = engine.analyzeEmail(safeEmail);
    console.assert(safeResult.prediction !== 'Error', 'Email analysis failed');
    
    // Phishing email
    const phishingEmail = 'URGENT ACTION REQUIRED! Verify your account immediately at http://verify-account.com or your account will be suspended!';
    const phishingResult = engine.analyzeEmail(phishingEmail);
    console.assert(phishingResult.riskScore > 0.5, 'Phishing detection failed');
    
    console.log('✓ Email analysis tests passed\n');
  }

  static testRiskScoring() {
    console.log('TEST: Risk Scoring');
    
    const engine = new ThreatDetectionEngine();
    
    // Test various URL features
    const features1 = {
      url_length: 50,
      has_https: 1,
      has_ip_address: 0,
      has_suspicious_keywords: 0,
      url_entropy: 3.5,
      query_param_count: 1,
      has_punycode: 0
    };
    const score1 = engine.calculateRiskScore(features1);
    console.assert(score1 < 0.3, `Low-risk URL should have low score, got ${score1}`);
    
    const features2 = {
      url_length: 150,
      has_https: 0,
      has_ip_address: 1,
      has_suspicious_keywords: 1,
      url_entropy: 5.5,
      query_param_count: 10,
      has_punycode: 1
    };
    const score2 = engine.calculateRiskScore(features2);
    console.assert(score2 > 0.5, `High-risk URL should have high score, got ${score2}`);
    
    console.log('✓ Risk scoring tests passed\n');
  }
}

// Run tests if in Node.js or browser console
if (typeof window !== 'undefined') {
  window.ThreatDetectionTests = ThreatDetectionTests;
  console.log('Tests available via ThreatDetectionTests.runAllTests()');
}

if (typeof require !== 'undefined') {
  // Run tests automatically in Node.js
  ThreatDetectionTests.runAllTests();
}
