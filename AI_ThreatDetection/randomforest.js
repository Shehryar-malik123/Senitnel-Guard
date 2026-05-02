/**
 * Random Forest Implementation for Threat Detection
 * Provides classification for phishing and malware detection
 * Optimized for real-time performance
 */

class RandomForestClassifier {
  constructor(options = {}) {
    this.trees = [];
    this.n_trees = options.n_trees || 5;
    this.max_depth = options.max_depth || 10;
    this.min_samples_split = options.min_samples_split || 2;
    this.feature_sample_rate = options.feature_sample_rate || 0.8; // Use 80% of features per tree
    this.isTrained = false;
    this.featureCount = 0;
    this.classes = [];
  }

  /**
   * Build a decision tree using feature importance
   */
  buildTree(features, labels, depth = 0) {
    if (depth >= this.max_depth || features.length === 0) {
      return { 
        type: 'leaf', 
        value: this.getMajorityClass(labels) 
      };
    }

    const bestSplit = this.findBestSplit(features, labels);
    if (bestSplit === null) {
      return { 
        type: 'leaf', 
        value: this.getMajorityClass(labels) 
      };
    }

    const { featureIndex, threshold, leftIndices, rightIndices } = bestSplit;
    const leftFeatures = leftIndices.map(i => features[i]);
    const leftLabels = leftIndices.map(i => labels[i]);
    const rightFeatures = rightIndices.map(i => features[i]);
    const rightLabels = rightIndices.map(i => labels[i]);

    return {
      type: 'node',
      featureIndex,
      threshold,
      left: this.buildTree(leftFeatures, leftLabels, depth + 1),
      right: this.buildTree(rightFeatures, rightLabels, depth + 1)
    };
  }

  /**
   * Find the best feature and threshold to split on
   */
  findBestSplit(features, labels) {
    let bestGain = 0;
    let bestSplit = null;

    for (let featureIdx = 0; featureIdx < features[0].length; featureIdx++) {
      const thresholds = new Set(features.map(f => f[featureIdx]));
      
      for (let threshold of thresholds) {
        const leftIndices = [];
        const rightIndices = [];

        features.forEach((feature, idx) => {
          if (feature[featureIdx] <= threshold) {
            leftIndices.push(idx);
          } else {
            rightIndices.push(idx);
          }
        });

        if (leftIndices.length === 0 || rightIndices.length === 0) continue;

        const gain = this.calculateInformationGain(labels, leftIndices, rightIndices);
        if (gain > bestGain) {
          bestGain = gain;
          bestSplit = { featureIndex: featureIdx, threshold, leftIndices, rightIndices };
        }
      }
    }

    return bestSplit;
  }

  /**
   * Calculate information gain using Gini impurity
   */
  calculateInformationGain(labels, leftIndices, rightIndices) {
    const totalGini = this.calculateGini(labels);
    const leftGini = this.calculateGini(leftIndices.map(i => labels[i]));
    const rightGini = this.calculateGini(rightIndices.map(i => labels[i]));

    const leftWeight = leftIndices.length / labels.length;
    const rightWeight = rightIndices.length / labels.length;

    return totalGini - (leftWeight * leftGini + rightWeight * rightGini);
  }

  /**
   * Calculate Gini impurity
   */
  calculateGini(labels) {
    const counts = {};
    labels.forEach(label => {
      counts[label] = (counts[label] || 0) + 1;
    });

    let gini = 1;
    Object.values(counts).forEach(count => {
      const probability = count / labels.length;
      gini -= probability * probability;
    });

    return gini;
  }

  /**
   * Get the majority class from labels
   */
  getMajorityClass(labels) {
    const counts = {};
    labels.forEach(label => {
      counts[label] = (counts[label] || 0) + 1;
    });
    return Object.keys(counts).reduce((a, b) => counts[a] > counts[b] ? a : b);
  }

  /**
   * Train the random forest with optimizations
   */
  train(features, labels) {
    console.log(`Training Random Forest with ${this.n_trees} trees...`);
    const startTime = Date.now();

    this.featureCount = features[0].length;
    this.classes = [...new Set(labels)];

    for (let i = 0; i < this.n_trees; i++) {
      const bootstrapSample = this.bootstrapSample(features, labels);
      const tree = this.buildTreeOptimized(bootstrapSample.features, bootstrapSample.labels);
      this.trees.push(tree);

      // Progress logging
      if ((i + 1) % Math.max(1, Math.floor(this.n_trees / 5)) === 0) {
        console.log(`Trained ${i + 1}/${this.n_trees} trees...`);
      }
    }

    this.isTrained = true;
    const trainingTime = Date.now() - startTime;
    console.log(`Random Forest training completed in ${trainingTime}ms`);
  }

  /**
   * Build tree with optimizations
   */
  buildTreeOptimized(features, labels, depth = 0) {
    if (depth >= this.max_depth || features.length < this.min_samples_split) {
      return {
        type: 'leaf',
        value: this.getMajorityClass(labels),
        samples: labels.length
      };
    }

    const bestSplit = this.findBestSplitOptimized(features, labels);
    if (bestSplit === null) {
      return {
        type: 'leaf',
        value: this.getMajorityClass(labels),
        samples: labels.length
      };
    }

    const { featureIndex, threshold, leftIndices, rightIndices } = bestSplit;
    const leftFeatures = leftIndices.map(i => features[i]);
    const leftLabels = leftIndices.map(i => labels[i]);
    const rightFeatures = rightIndices.map(i => features[i]);
    const rightLabels = rightIndices.map(i => labels[i]);

    return {
      type: 'node',
      featureIndex,
      threshold,
      left: this.buildTreeOptimized(leftFeatures, leftLabels, depth + 1),
      right: this.buildTreeOptimized(rightFeatures, rightLabels, depth + 1),
      samples: labels.length
    };
  }

  /**
   * Optimized split finding with feature sampling
   */
  findBestSplitOptimized(features, labels) {
    const numFeatures = Math.floor(this.featureCount * this.feature_sample_rate);
    const featureIndices = this.sampleFeatures(numFeatures);

    let bestGain = 0;
    let bestSplit = null;

    for (let featureIdx of featureIndices) {
      const thresholds = this.getUniqueValues(features, featureIdx);

      for (let threshold of thresholds) {
        const leftIndices = [];
        const rightIndices = [];

        features.forEach((feature, idx) => {
          if (feature[featureIdx] <= threshold) {
            leftIndices.push(idx);
          } else {
            rightIndices.push(idx);
          }
        });

        if (leftIndices.length === 0 || rightIndices.length === 0) continue;

        const gain = this.calculateInformationGain(labels, leftIndices, rightIndices);
        if (gain > bestGain) {
          bestGain = gain;
          bestSplit = { featureIndex: featureIdx, threshold, leftIndices, rightIndices };
        }
      }
    }

    return bestSplit;
  }

  /**
   * Sample random features for each tree
   */
  sampleFeatures(numFeatures) {
    const indices = [];
    const availableFeatures = Array.from({length: this.featureCount}, (_, i) => i);

    for (let i = 0; i < numFeatures && availableFeatures.length > 0; i++) {
      const randomIndex = Math.floor(Math.random() * availableFeatures.length);
      indices.push(availableFeatures[randomIndex]);
      availableFeatures.splice(randomIndex, 1);
    }

    return indices;
  }

  /**
   * Get unique values for a feature (optimized)
   */
  getUniqueValues(features, featureIdx) {
    const values = new Set();
    features.forEach(feature => values.add(feature[featureIdx]));
    return Array.from(values).sort((a, b) => a - b);
  }

  /**
   * Save model to JSON
   */
  saveModel() {
    return {
      n_trees: this.n_trees,
      max_depth: this.max_depth,
      featureCount: this.featureCount,
      classes: this.classes,
      trees: this.trees,
      isTrained: this.isTrained
    };
  }

  /**
   * Load model from JSON
   */
  loadModel(modelData) {
    this.n_trees = modelData.n_trees;
    this.max_depth = modelData.max_depth;
    this.featureCount = modelData.featureCount;
    this.classes = modelData.classes;
    this.trees = modelData.trees;
    this.isTrained = modelData.isTrained;
    console.log('Random Forest model loaded successfully');
  }

  /**
   * Train the random forest (legacy method for compatibility)
   */
  train(features, labels) {
    this.trainOptimized(features, labels);
  }

  /**
   * Create a bootstrap sample from the data
   */
  bootstrapSample(features, labels) {
    const n = features.length;
    const sampleFeatures = [];
    const sampleLabels = [];

    for (let i = 0; i < n; i++) {
      const randomIdx = Math.floor(Math.random() * n);
      sampleFeatures.push(features[randomIdx]);
      sampleLabels.push(labels[randomIdx]);
    }

    return { features: sampleFeatures, labels: sampleLabels };
  }

  /**
   * Predict using a single tree
   */
  predictTree(tree, feature) {
    if (tree.type === 'leaf') {
      return tree.value;
    }

    if (feature[tree.featureIndex] <= tree.threshold) {
      return this.predictTree(tree.left, feature);
    } else {
      return this.predictTree(tree.right, feature);
    }
  }

  /**
   * Predict using the ensemble
   */
  predict(features) {
    const predictions = this.trees.map(tree => this.predictTree(tree, features));
    
    const counts = {};
    predictions.forEach(pred => {
      counts[pred] = (counts[pred] || 0) + 1;
    });

    return Object.keys(counts).reduce((a, b) => counts[a] > counts[b] ? a : b);
  }

  /**
   * Calculate prediction confidence
   */
  predictWithConfidence(features) {
    const predictions = this.trees.map(tree => this.predictTree(tree, features));
    const counts = {};
    predictions.forEach(pred => {
      counts[pred] = (counts[pred] || 0) + 1;
    });

    const prediction = Object.keys(counts).reduce((a, b) => counts[a] > counts[b] ? a : b);
    const confidence = counts[prediction] / this.n_trees;

    return { prediction, confidence };
  }
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
  module.exports = RandomForestClassifier;
}
