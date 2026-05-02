/**
 * Main Threat Detection Script
 * Integrates Random Forest and Feature Extraction for phishing detection
 */

class ThreatDetectionEngine {
  constructor(options = {}) {
    this.model = null;
    this.isModelTrained = false;
    this.featureNames = [
      'url_length', 'domain_length', 'subdomain_count', 'has_https',
      'slash_count', 'dot_count', 'hyphen_count', 'underscore_count',
      'has_suspicious_keywords', 'query_param_count', 'url_entropy',
      'has_ip_address', 'has_punycode', 'tld_length', 'numeric_ratio',
      'special_char_ratio'
    ];
    this.modelName = options.modelName || 'default_phishing_model';
    this.modelManager = null;
    this.performanceMode = options.performanceMode || 'balanced'; // 'fast', 'balanced', 'accurate'
    this.useCache = options.useCache !== false;

    // Initialize model manager
    this.initModelManager();
  }

  async initModelManager() {
    try {
      // Load model manager
      if (typeof getModelManager !== 'undefined') {
        this.modelManager = getModelManager();
      } else if (typeof require !== 'undefined') {
        const { getModelManager } = require('./model_manager.js');
        this.modelManager = getModelManager();
      }

      // Try to load existing model
      if (this.modelManager) {
        this.model = await this.modelManager.getModel(this.modelName, RandomForestClassifier);
        if (this.model && this.model.isTrained) {
          this.isModelTrained = true;
          console.log(`Loaded trained model: ${this.modelName}`);
        }
      }
    } catch (error) {
      console.warn('Failed to initialize model manager:', error);
    }

    // Fallback: create new model
    if (!this.model) {
      this.model = new RandomForestClassifier({
        n_trees: this.performanceMode === 'fast' ? 3 : this.performanceMode === 'accurate' ? 10 : 5,
        max_depth: this.performanceMode === 'fast' ? 5 : this.performanceMode === 'accurate' ? 15 : 10
      });
    }
  }

  /**
   * Analyze a URL for phishing risk (optimized for real-time)
   */
  async analyzeURL(url) {
    const startTime = performance.now();

    try {
      // Input validation
      if (!url || typeof url !== 'string') {
        throw new Error('Invalid URL provided');
      }

      // Extract features
      const features = FeatureExtractor.extractURLFeatures(url);
      const featureArray = FeatureExtractor.featuresToArray(features, this.featureNames);

      let prediction = 'Safe';
      let confidence = 0.5;
      let riskScore = this.calculateRiskScore(features);
      let modelUsed = 'heuristic';

      // Use ML model if available
      if (this.isModelTrained && this.model) {
        try {
          const result = this.model.predictWithConfidence(featureArray);
          prediction = result.prediction === 'phishing' ? 'Phishing' : 'Safe';
          confidence = result.confidence;
          modelUsed = 'ml';
        } catch (modelError) {
          console.warn('ML model prediction failed, falling back to heuristic:', modelError);
          prediction = riskScore > 0.5 ? 'Phishing' : 'Safe';
          confidence = Math.abs(riskScore - 0.5) + 0.1;
        }
      } else {
        prediction = riskScore > 0.5 ? 'Phishing' : 'Safe';
        confidence = Math.abs(riskScore - 0.5) + 0.1;
      }

      const analysisTime = performance.now() - startTime;

      // Update performance stats
      if (this.modelManager) {
        this.modelManager.updatePerformanceStats(this.modelName, analysisTime, false);
      }

      const result = {
        url,
        prediction,
        confidence: parseFloat(confidence.toFixed(3)),
        riskScore: parseFloat(riskScore.toFixed(3)),
        features,
        details: this.generateDetails(features, riskScore),
        metadata: {
          modelUsed,
          analysisTime: parseFloat(analysisTime.toFixed(2)),
          performanceMode: this.performanceMode,
          cached: false
        }
      };

      return result;
    } catch (error) {
      const analysisTime = performance.now() - startTime;

      return {
        url,
        prediction: 'Error',
        confidence: 0,
        riskScore: 0,
        error: error.message,
        metadata: {
          analysisTime: parseFloat(analysisTime.toFixed(2)),
          performanceMode: this.performanceMode
        }
      };
    }
  }

  /**
   * Analyze email text for phishing risk
   */
  analyzeEmail(emailText) {
    try {
      const features = FeatureExtractor.extractEmailFeatures(emailText);
      let riskScore = this.calculateEmailRiskScore(features);

      const prediction = riskScore > 0.5 ? 'Phishing' : 'Safe';
      const confidence = Math.abs(riskScore - 0.5) + 0.1;

      return {
        prediction,
        confidence: parseFloat(confidence.toFixed(2)),
        riskScore: parseFloat(riskScore.toFixed(2)),
        features,
        details: this.generateEmailDetails(features, riskScore)
      };
    } catch (error) {
      return {
        prediction: 'Error',
        confidence: 0,
        riskScore: 0,
        error: error.message
      };
    }
  }

  /**
   * Calculate risk score for URL
   */
  calculateRiskScore(features) {
    let score = 0;

    // Penalize longer URLs
    if (features.url_length > 75) score += 0.1;

    // Penalize lack of HTTPS
    if (features.has_https === 0) score += 0.15;

    // Penalize IP addresses
    if (features.has_ip_address === 1) score += 0.25;

    // Penalize suspicious keywords
    if (features.has_suspicious_keywords === 1) score += 0.2;

    // Penalize high entropy URLs
    if (features.url_entropy > 4.5) score += 0.1;

    // Penalize too many parameters
    if (features.query_param_count > 5) score += 0.1;

    // Reward HTTPS
    if (features.has_https === 1) score -= 0.1;

    // Penalize punycode domains
    if (features.has_punycode === 1) score += 0.15;

    // Normalize to 0-1
    return Math.min(1, Math.max(0, score));
  }

  /**
   * Calculate risk score for email
   */
  calculateEmailRiskScore(features) {
    let score = 0;

    // Penalize urgency
    if (features.has_urgency === 1) score += 0.2;

    // Penalize suspicious keywords
    if (features.has_suspicious_keywords === 1) score += 0.2;

    // Penalize form fields
    if (features.has_form_fields === 1) score += 0.25;

    // Penalize URLs in email
    if (features.url_count > 0) score += 0.1 * Math.min(features.url_count, 3);

    // Penalize hidden links
    if (features.has_hidden_links === 1) score += 0.15;

    // Penalize high exclamation count
    if (features.exclamation_count > 3) score += 0.1;

    // Penalize high capital ratio
    if (features.capital_ratio > 0.3) score += 0.1;

    // Normalize to 0-1
    return Math.min(1, Math.max(0, score));
  }

  /**
   * Generate detailed analysis for URL
   */
  generateDetails(features, riskScore) {
    const details = [];

    if (features.url_length > 75) details.push('⚠ Very long URL (potential obfuscation)');
    if (features.has_https === 0) details.push('⚠ No HTTPS (unencrypted connection)');
    if (features.has_ip_address === 1) details.push('🔴 IP address instead of domain (high risk)');
    if (features.has_suspicious_keywords === 1) details.push('⚠ Contains suspicious keywords');
    if (features.url_entropy > 4.5) details.push('⚠ High URL entropy (possible encoding)');
    if (features.query_param_count > 5) details.push('⚠ Many query parameters (potential tracking)');
    if (features.has_punycode === 1) details.push('⚠ Internationalized domain (potential spoofing)');

    if (details.length === 0) details.push('✓ URL appears safe');

    return details;
  }

  /**
   * Generate detailed analysis for email
   */
  generateEmailDetails(features, riskScore) {
    const details = [];

    if (features.has_urgency === 1) details.push('⚠ Contains urgency language');
    if (features.has_suspicious_keywords === 1) details.push('⚠ Contains suspicious keywords');
    if (features.has_form_fields === 1) details.push('🔴 Requests account information (high risk)');
    if (features.url_count > 0) details.push(`⚠ Contains ${features.url_count} URL(s)`);
    if (features.has_hidden_links === 1) details.push('⚠ Contains hidden or deceptive links');
    if (features.exclamation_count > 3) details.push('⚠ Excessive exclamation marks');
    if (features.capital_ratio > 0.3) details.push('⚠ Excessive capital letters');

    if (details.length === 0) details.push('✓ Email appears safe');

    return details;
  }

  /**
   * Train the model with sample data and optionally save it
   */
  async trainModel(trainingData, saveModel = true) {
    if (!trainingData || trainingData.length === 0) {
      throw new Error('No training data provided');
    }

    console.log(`Training threat detection model with ${trainingData.length} samples...`);

    const features = [];
    const labels = [];

    // Prepare training data
    trainingData.forEach(sample => {
      if (sample.url && sample.label) {
        const urlFeatures = FeatureExtractor.extractURLFeatures(sample.url);
        const featureArray = FeatureExtractor.featuresToArray(urlFeatures, this.featureNames);
        features.push(featureArray);
        labels.push(sample.label.toLowerCase()); // 'phishing' or 'safe'
      }
    });

    if (features.length === 0) {
      throw new Error('No valid training samples found');
    }

    // Train the model
    this.model.train(features, labels);
    this.isModelTrained = true;

    console.log(`Model trained with ${features.length} samples`);

    // Save the model if requested
    if (saveModel && this.modelManager) {
      try {
        await this.modelManager.saveModel(this.model, this.modelName, {
          trainingSamples: features.length,
          featureCount: this.featureNames.length,
          performanceMode: this.performanceMode,
          classes: [...new Set(labels)]
        });
        console.log(`Model saved as: ${this.modelName}`);
      } catch (saveError) {
        console.warn('Failed to save model:', saveError);
      }
    }

    return {
      samplesTrained: features.length,
      features: this.featureNames.length,
      classes: [...new Set(labels)]
    };
  }

  /**
   * Load a pre-trained model
   */
  async loadModel(modelName = null) {
    const nameToLoad = modelName || this.modelName;

    if (!this.modelManager) {
      throw new Error('Model manager not available');
    }

    this.model = await this.modelManager.getModel(nameToLoad, RandomForestClassifier);
    if (this.model && this.model.isTrained) {
      this.isModelTrained = true;
      this.modelName = nameToLoad;
      console.log(`Loaded model: ${nameToLoad}`);
      return true;
    }

    return false;
  }

  /**
   * Get performance statistics
   */
  getPerformanceStats() {
    if (this.modelManager) {
      return this.modelManager.getPerformanceStats(this.modelName);
    }

    return {
      totalPredictions: 0,
      averageResponseTime: 0,
      cacheHitRate: 0,
      lastUsed: null
    };
  }

  /**
   * List available models
   */
  listAvailableModels() {
    if (this.modelManager) {
      return this.modelManager.listModels();
    }
    return [];
  }

  /**
   * Batch analyze multiple URLs
   */
  analyzeMultipleURLs(urls) {
    return urls.map(url => this.analyzeURL(url));
  }

  /**
   * Get risk level as text
   */
  getRiskLevel(riskScore) {
    if (riskScore < 0.2) return 'Very Low';
    if (riskScore < 0.4) return 'Low';
    if (riskScore < 0.6) return 'Medium';
    if (riskScore < 0.8) return 'High';
    return 'Very High';
  }
}

// Initialize globally if needed
let threatEngine = null;

function initThreatDetection() {
  threatEngine = new ThreatDetectionEngine();
  console.log('Threat Detection Engine initialized');
  return threatEngine;
}

// Auto-initialize if in browser
if (typeof window !== 'undefined') {
  window.ThreatDetectionEngine = ThreatDetectionEngine;
  window.initThreatDetection = initThreatDetection;
}

// Export for Node.js
if (typeof module !== 'undefined' && module.exports) {
  module.exports = ThreatDetectionEngine;
}
