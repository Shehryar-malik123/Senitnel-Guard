/**
 * Model Manager for Threat Detection
 * Handles model persistence, loading, and performance monitoring
 */

class ModelManager {
  constructor() {
    this.models = new Map();
    this.performanceStats = new Map();
    this.modelVersions = new Map();
  }

  /**
   * Save a trained model to storage
   */
  async saveModel(model, modelName, metadata = {}) {
    try {
      const modelData = {
        name: modelName,
        type: model.constructor.name,
        data: model.saveModel ? model.saveModel() : model,
        metadata: {
          ...metadata,
          savedAt: new Date().toISOString(),
          version: this.getNextVersion(modelName)
        }
      };

      // In browser environment, use localStorage
      if (typeof window !== 'undefined' && window.localStorage) {
        const key = `threat_model_${modelName}`;
        localStorage.setItem(key, JSON.stringify(modelData));
        console.log(`Model ${modelName} saved to localStorage`);
      }
      // In Node.js environment, use file system
      else if (typeof require !== 'undefined') {
        const fs = require('fs');
        const path = require('path');
        const modelsDir = path.join(__dirname, 'models');
        if (!fs.existsSync(modelsDir)) {
          fs.mkdirSync(modelsDir, { recursive: true });
        }
        const filePath = path.join(modelsDir, `${modelName}.json`);
        fs.writeFileSync(filePath, JSON.stringify(modelData, null, 2));
        console.log(`Model ${modelName} saved to ${filePath}`);
      }

      this.models.set(modelName, model);
      this.modelVersions.set(modelName, modelData.metadata.version);

      return true;
    } catch (error) {
      console.error(`Failed to save model ${modelName}:`, error);
      return false;
    }
  }

  /**
   * Load a model from storage
   */
  async loadModel(modelName, modelClass = null) {
    try {
      let modelData = null;

      // Try loading from localStorage (browser)
      if (typeof window !== 'undefined' && window.localStorage) {
        const key = `threat_model_${modelName}`;
        const stored = localStorage.getItem(key);
        if (stored) {
          modelData = JSON.parse(stored);
        }
      }
      // Try loading from file system (Node.js)
      else if (typeof require !== 'undefined') {
        const fs = require('fs');
        const path = require('path');
        const filePath = path.join(__dirname, 'models', `${modelName}.json`);

        if (fs.existsSync(filePath)) {
          const data = fs.readFileSync(filePath, 'utf8');
          modelData = JSON.parse(data);
        }
      }

      if (!modelData) {
        console.warn(`Model ${modelName} not found`);
        return null;
      }

      // Create model instance
      let model;
      if (modelClass) {
        model = new modelClass();
      } else {
        // Auto-detect model class
        switch (modelData.type) {
          case 'RandomForestClassifier':
            model = new RandomForestClassifier();
            break;
          default:
            console.error(`Unknown model type: ${modelData.type}`);
            return null;
        }
      }

      // Load model data
      if (model.loadModel) {
        model.loadModel(modelData.data);
      } else {
        Object.assign(model, modelData.data);
      }

      this.models.set(modelName, model);
      if (modelData.metadata && modelData.metadata.version) {
        this.modelVersions.set(modelName, modelData.metadata.version);
      }

      console.log(`Model ${modelName} loaded successfully`);
      return model;
    } catch (error) {
      console.error(`Failed to load model ${modelName}:`, error);
      return null;
    }
  }

  /**
   * Get a cached model or load it if not available
   */
  async getModel(modelName, modelClass = null) {
    if (this.models.has(modelName)) {
      return this.models.get(modelName);
    }

    return await this.loadModel(modelName, modelClass);
  }

  /**
   * Train and save a model with sample data
   */
  async trainAndSaveModel(modelName, model, trainingData, metadata = {}) {
    console.log(`Training model ${modelName}...`);
    const startTime = Date.now();

    try {
      // Prepare training data
      const features = [];
      const labels = [];

      trainingData.forEach(sample => {
        if (sample.url && sample.label) {
          const urlFeatures = FeatureExtractor.extractURLFeatures(sample.url);
          const featureArray = FeatureExtractor.featuresToArray(urlFeatures, model.featureNames || []);
          features.push(featureArray);
          labels.push(sample.label);
        }
      });

      if (features.length === 0) {
        throw new Error('No valid training data provided');
      }

      // Train the model
      model.train(features, labels);

      const trainingTime = Date.now() - startTime;

      // Save the model
      const saveMetadata = {
        ...metadata,
        trainingTime,
        trainingSamples: features.length,
        featureCount: features[0].length,
        classes: [...new Set(labels)]
      };

      await this.saveModel(model, modelName, saveMetadata);

      console.log(`Model ${modelName} trained and saved in ${trainingTime}ms`);
      return model;
    } catch (error) {
      console.error(`Failed to train model ${modelName}:`, error);
      throw error;
    }
  }

  /**
   * Get performance statistics for a model
   */
  getPerformanceStats(modelName) {
    return this.performanceStats.get(modelName) || {
      totalPredictions: 0,
      averageResponseTime: 0,
      cacheHitRate: 0,
      lastUsed: null
    };
  }

  /**
   * Update performance statistics
   */
  updatePerformanceStats(modelName, responseTime, cacheHit = false) {
    const stats = this.getPerformanceStats(modelName);
    const totalPredictions = stats.totalPredictions + 1;
    const averageResponseTime = ((stats.averageResponseTime * stats.totalPredictions) + responseTime) / totalPredictions;

    this.performanceStats.set(modelName, {
      totalPredictions,
      averageResponseTime,
      cacheHitRate: cacheHit ? ((stats.cacheHitRate * stats.totalPredictions) + 1) / totalPredictions :
                               (stats.cacheHitRate * stats.totalPredictions) / totalPredictions,
      lastUsed: new Date().toISOString()
    });
  }

  /**
   * Get next version number for a model
   */
  getNextVersion(modelName) {
    const currentVersion = this.modelVersions.get(modelName) || 0;
    return currentVersion + 1;
  }

  /**
   * List all available models
   */
  listModels() {
    const models = [];

    // Check localStorage (browser)
    if (typeof window !== 'undefined' && window.localStorage) {
      for (let i = 0; i < localStorage.length; i++) {
        const key = localStorage.key(i);
        if (key && key.startsWith('threat_model_')) {
          const modelName = key.replace('threat_model_', '');
          try {
            const data = JSON.parse(localStorage.getItem(key));
            models.push({
              name: modelName,
              type: data.type,
              version: data.metadata?.version || 1,
              savedAt: data.metadata?.savedAt,
              storage: 'localStorage'
            });
          } catch (e) {
            // Skip invalid entries
          }
        }
      }
    }

    // Check file system (Node.js)
    if (typeof require !== 'undefined') {
      try {
        const fs = require('fs');
        const path = require('path');
        const modelsDir = path.join(__dirname, 'models');

        if (fs.existsSync(modelsDir)) {
          const files = fs.readdirSync(modelsDir);
          files.forEach(file => {
            if (file.endsWith('.json')) {
              const modelName = file.replace('.json', '');
              try {
                const filePath = path.join(modelsDir, file);
                const data = JSON.parse(fs.readFileSync(filePath, 'utf8'));
                models.push({
                  name: modelName,
                  type: data.type,
                  version: data.metadata?.version || 1,
                  savedAt: data.metadata?.savedAt,
                  storage: 'filesystem'
                });
              } catch (e) {
                // Skip invalid files
              }
            }
          });
        }
      } catch (e) {
        // Skip filesystem check if not available
      }
    }

    return models;
  }

  /**
   * Delete a model
   */
  async deleteModel(modelName) {
    try {
      // Remove from localStorage (browser)
      if (typeof window !== 'undefined' && window.localStorage) {
        const key = `threat_model_${modelName}`;
        localStorage.removeItem(key);
      }

      // Remove from filesystem (Node.js)
      if (typeof require !== 'undefined') {
        const fs = require('fs');
        const path = require('path');
        const filePath = path.join(__dirname, 'models', `${modelName}.json`);

        if (fs.existsSync(filePath)) {
          fs.unlinkSync(filePath);
        }
      }

      // Remove from cache
      this.models.delete(modelName);
      this.modelVersions.delete(modelName);
      this.performanceStats.delete(modelName);

      console.log(`Model ${modelName} deleted successfully`);
      return true;
    } catch (error) {
      console.error(`Failed to delete model ${modelName}:`, error);
      return false;
    }
  }
}

// Global instance
let modelManagerInstance = null;

function getModelManager() {
  if (!modelManagerInstance) {
    modelManagerInstance = new ModelManager();
  }
  return modelManagerInstance;
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
  module.exports = { ModelManager, getModelManager };
} else if (typeof window !== 'undefined') {
  window.ModelManager = ModelManager;
  window.getModelManager = getModelManager;
}