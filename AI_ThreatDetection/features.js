/**
 * Feature Extraction for Threat Detection
 * Extracts features from URLs and emails for ML classification
 */

class FeatureExtractor {
  /**
   * Extract features from a URL
   */
  static extractURLFeatures(url) {
    const features = {};

    // URL length
    features.url_length = url.length;

    // Domain length
    const domain = this.extractDomain(url);
    features.domain_length = domain.length;

    // Number of subdomains
    features.subdomain_count = (domain.match(/\./g) || []).length;

    // Has HTTPS
    features.has_https = url.startsWith('https') ? 1 : 0;

    // Number of slashes
    features.slash_count = (url.match(/\//g) || []).length;

    // Number of dots
    features.dot_count = (url.match(/\./g) || []).length;

    // Number of hyphens
    features.hyphen_count = (url.match(/-/g) || []).length;

    // Number of underscores
    features.underscore_count = (url.match(/_/g) || []).length;

    // Has suspicious keywords
    features.has_suspicious_keywords = this.hasSuspiciousKeywords(url) ? 1 : 0;

    // Number of query parameters
    const queryParams = url.split('?')[1] || '';
    features.query_param_count = queryParams.split('&').length;

    // URL entropy (randomness)
    features.url_entropy = this.calculateEntropy(url);

    // Has IP address instead of domain
    features.has_ip_address = this.isIPAddress(domain) ? 1 : 0;

    // Punycode (internationalized domain)
    features.has_punycode = domain.includes('xn--') ? 1 : 0;

    // TLD length
    const tld = domain.split('.').pop();
    features.tld_length = tld.length;

    // Numeric characters ratio
    features.numeric_ratio = (url.match(/\d/g) || []).length / url.length;

    return features;
  }

  static extractDomain(url) {
    try {
      const u = new URL(url);
      return u.hostname || '';
    } catch (e) {
      // fallback simple parse
      return url.replace(/https?:\/\//, '').split('/')[0] || '';
    }
  }

  static hasSuspiciousKeywords(url) {
    const keywords = ['login', 'verify', 'secure', 'account', 'reset', 'bank', 'update', 'confirm'];
    return keywords.some(k => url.toLowerCase().includes(k));
  }

  static calculateEntropy(s) {
    if (!s) return 0;
    const map = {};
    for (let i=0;i<s.length;i++) map[s[i]] = (map[s[i]]||0) + 1;
    let entropy = 0;
    Object.values(map).forEach(count => {
      const p = count / s.length;
      entropy -= p * Math.log2(p);
    });
    return entropy;
  }

  static isIPAddress(host) {
    return /^\d{1,3}(?:\.\d{1,3}){3}$/.test(host);
  }
}

module.exports = FeatureExtractor;
/**
 * Feature Extraction for Threat Detection
 * Extracts features from URLs and emails for ML classification
 */

class FeatureExtractor {
  // Pre-computed suspicious keywords for faster lookup
  static SUSPICIOUS_KEYWORDS = new Set([
    'login', 'verify', 'secure', 'account', 'reset', 'bank', 'update', 'confirm',
    'password', 'signin', 'authenticate', 'validate', 'paypal', 'amazon', 'ebay'
  ]);

  // Pre-computed feature normalization ranges (learned from training data)
  static FEATURE_RANGES = {
    url_length: { min: 0, max: 500 },
    domain_length: { min: 0, max: 100 },
    subdomain_count: { min: 0, max: 10 },
    slash_count: { min: 0, max: 20 },
    dot_count: { min: 0, max: 20 },
    hyphen_count: { min: 0, max: 10 },
    underscore_count: { min: 0, max: 10 },
    query_param_count: { min: 0, max: 50 },
    url_entropy: { min: 0, max: 8 },
    tld_length: { min: 0, max: 10 },
    numeric_ratio: { min: 0, max: 1 },
    special_char_ratio: { min: 0, max: 1 }
  };

  /**
   * Extract features from a URL (optimized for speed)
   */
  static extractURLFeatures(url) {
    if (!url || typeof url !== 'string') {
      return this.getEmptyFeatureSet();
    }

    const features = {};
    const urlLower = url.toLowerCase();

    // Basic length features
    features.url_length = url.length;

    // Domain extraction (optimized)
    const domain = this.extractDomain(url);
    features.domain_length = domain.length;

    // Count features using single pass where possible
    const counts = this.countCharacters(url);
    features.slash_count = counts.slash;
    features.dot_count = counts.dot;
    features.hyphen_count = counts.hyphen;
    features.underscore_count = counts.underscore;
    features.numeric_ratio = counts.numeric / url.length;

    // Subdomain count
    features.subdomain_count = (domain.match(/\./g) || []).length;

    // Protocol check
    features.has_https = url.startsWith('https') ? 1 : 0;

    // Suspicious keywords check (optimized with Set)
    features.has_suspicious_keywords = this.hasSuspiciousKeywords(urlLower) ? 1 : 0;

    // Query parameters
    const queryIndex = url.indexOf('?');
    if (queryIndex !== -1) {
      const queryParams = url.substring(queryIndex + 1);
      features.query_param_count = queryParams.split('&').length;
    } else {
      features.query_param_count = 0;
    }

    // Entropy calculation (optimized)
    features.url_entropy = this.calculateEntropy(url);

    // Domain analysis
    features.has_ip_address = this.isIPAddress(domain) ? 1 : 0;
    features.has_punycode = domain.includes('xn--') ? 1 : 0;

    // TLD analysis
    const tld = domain.split('.').pop();
    features.tld_length = tld ? tld.length : 0;

    // Special characters ratio
    features.special_char_ratio = (url.match(/[^a-zA-Z0-9]/g) || []).length / url.length;

    return features;
  }

  /**
   * Optimized character counting in single pass
   */
  static countCharacters(str) {
    let slash = 0, dot = 0, hyphen = 0, underscore = 0, numeric = 0;

    for (let i = 0; i < str.length; i++) {
      const char = str[i];
      switch (char) {
        case '/': slash++; break;
        case '.': dot++; break;
        case '-': hyphen++; break;
        case '_': underscore++; break;
      }
      if (char >= '0' && char <= '9') numeric++;
    }

    return { slash, dot, hyphen, underscore, numeric };
  }

  /**
   * Get empty feature set for error handling
   */
  static getEmptyFeatureSet() {
    return {
      url_length: 0,
      domain_length: 0,
      subdomain_count: 0,
      has_https: 0,
      slash_count: 0,
      dot_count: 0,
      hyphen_count: 0,
      underscore_count: 0,
      has_suspicious_keywords: 0,
      query_param_count: 0,
      url_entropy: 0,
      has_ip_address: 0,
      has_punycode: 0,
      tld_length: 0,
      numeric_ratio: 0,
      special_char_ratio: 0
    };
  }

  /**
   * Extract features from email text
   */
  static extractEmailFeatures(emailText) {
    const features = {};

    const textLower = emailText.toLowerCase();

    // Email length
    features.email_length = emailText.length;

    // Number of words
    features.word_count = emailText.split(/\s+/).length;

    // Average word length
    const words = emailText.split(/\s+/);
    features.avg_word_length = words.reduce((sum, w) => sum + w.length, 0) / words.length;

    // Has urgency keywords
    features.has_urgency = this.hasUrgencyKeywords(textLower) ? 1 : 0;

    // Has suspicious keywords
    features.has_suspicious_keywords = this.hasSuspiciousKeywords(textLower) ? 1 : 0;

    // Number of URLs in email
    features.url_count = (emailText.match(/http[s]?:\/\/[^\s]+/g) || []).length;

    // Number of email addresses
    features.email_count = (emailText.match(/[^\s@]+@[^\s@]+\.[^\s@]+/g) || []).length;

    // Number of capital letters
    features.capital_letter_count = (emailText.match(/[A-Z]/g) || []).length;

    // Capital letter ratio
    features.capital_ratio = features.capital_letter_count / emailText.length;

    // Has links with mismatched text
    features.has_hidden_links = this.hasHiddenLinks(emailText) ? 1 : 0;

    // Exclamation mark count
    features.exclamation_count = (emailText.match(/!/g) || []).length;

    // Question mark count
    features.question_count = (emailText.match(/\?/g) || []).length;

    // Punctuation density
    features.punctuation_density = (emailText.match(/[!?.;,]/g) || []).length / emailText.length;

    // Contains form fields
    features.has_form_fields = (emailText.match(/password|username|login|account|verify/gi) || []).length > 0 ? 1 : 0;

    return features;
  }

  /**
   * Extract domain from URL
   */
  static extractDomain(url) {
    try {
      const urlObj = new URL(url);
      return urlObj.hostname;
    } catch {
      const match = url.match(/(?:https?:\/\/)?([^\/]+)/);
      return match ? match[1] : '';
    }
  }

  /**
   * Check if text contains suspicious keywords (optimized)
   */
  static hasSuspiciousKeywords(text) {
    // Check common phishing keywords
    for (let keyword of this.SUSPICIOUS_KEYWORDS) {
      if (text.includes(keyword)) return true;
    }

    // Check for suspicious phrases
    const suspiciousPhrases = [
      'click here', 'verify your', 'update required', 'confirm your',
      'action required', 'urgent action', 'immediate attention',
      'act now', 'account suspended', 'account locked'
    ];

    return suspiciousPhrases.some(phrase => text.includes(phrase));
  }

  /**
   * Check if text contains urgency keywords
   */
  static hasUrgencyKeywords(text) {
    const keywords = ['urgent', 'immediately', 'asap', 'now', 'today', 'expire', 'deadline'];
    return keywords.some(keyword => text.includes(keyword));
  }

  /**
   * Check if email has hidden links
   */
  static hasHiddenLinks(text) {
    const urlPattern = /http[s]?:\/\/[^\s]+/g;
    const urls = text.match(urlPattern) || [];
    return urls.some(url => !text.includes(url));
  }

  /**
   * Check if string is an IP address
   */
  static isIPAddress(str) {
    const ipPattern = /^(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$/;
    return ipPattern.test(str);
  }

  /**
   * Calculate Shannon entropy
   */
  static calculateEntropy(str) {
    const len = str.length;
    const frequencies = {};

    for (let i = 0; i < len; i++) {
      frequencies[str[i]] = (frequencies[str[i]] || 0) + 1;
    }

    let entropy = 0;
    for (let char in frequencies) {
      const p = frequencies[char] / len;
      entropy -= p * Math.log2(p);
    }

    return entropy;
  }

  /**
   * Convert feature object to array
   */
  static featuresToArray(features, featureNames) {
    return featureNames.map(name => features[name] || 0);
  }

  /**
   * Normalize features to 0-1 range
   */
  static normalizeFeatures(features, min, max) {
    const normalized = {};
    for (let key in features) {
      normalized[key] = (features[key] - min[key]) / (max[key] - min[key] || 1);
    }
    return normalized;
  }
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
  module.exports = FeatureExtractor;
}
