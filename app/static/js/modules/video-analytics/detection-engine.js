/**
 * Detection Engine Module
 * Handles AI model loading, object detection, and prediction filtering
 * @module DetectionEngine
 */

class DetectionEngine {
  /**
   * Create a detection engine
   * @param {Object} config - Detection configuration
   */
  constructor(config = {}) {
    this.model = null;
    this.config = {
      detectPeople: true,
      detectVehicles: true,
      detectAnimals: false,
      detectSports: false,
      detectFurniture: false,
      detectPaymentSystems: false,
      detectObjects: true,
      confidenceThreshold: 0.5,
      detectionFPS: 5,
      // Enhanced detection settings for better person detection
      personConfidenceThreshold: 0.2, // Very low threshold (20%) for difficult poses/angles
      maxDetections: 50, // High number to catch all people in scene
      ...config
    };

    // Object class definitions
    this.vehicleClasses = ['car', 'truck', 'bus', 'motorcycle', 'bicycle'];
    this.personClass = ['person'];
    this.animalClasses = [
      'bird',
      'cat',
      'dog',
      'horse',
      'sheep',
      'cow',
      'elephant',
      'bear',
      'zebra',
      'giraffe'
    ];
    this.sportsClasses = [
      'sports ball',
      'baseball bat',
      'baseball glove',
      'skateboard',
      'surfboard',
      'tennis racket',
      'frisbee',
      'skis',
      'snowboard',
      'kite'
    ];
    this.furnitureClasses = [
      'chair',
      'couch',
      'bed',
      'dining table',
      'toilet',
      'tv',
      'laptop',
      'mouse',
      'keyboard',
      'cell phone'
    ];
    this.paymentSystemClasses = [
      'laptop',
      'keyboard',
      'mouse',
      'cell phone',
      'tv',
      'book',
      'bottle',
      'cup'
    ];

    // Classes to exclude due to frequent misidentification
    this.excludedClasses = [
      'oven', // Frequently misidentifies ATMs, vending machines, etc.
      'microwave', // Similar issues
      'toaster', // Rarely useful in outdoor/security scenarios
      'sink' // Often misidentified
    ];

    this.isModelLoaded = false;
    this.detectionInProgress = false;
  }

  /**
   * Load the COCO-SSD model
   * @async
   * @returns {Promise<boolean>} True if model loaded successfully
   * @throws {Error} If model fails to load
   */
  async loadModel() {
    try {
      console.log('Loading COCO-SSD model...');
      this.model = await cocoSsd.load();
      this.isModelLoaded = true;
      console.log('COCO-SSD model loaded successfully');
      return true;
    } catch (error) {
      this.isModelLoaded = false;
      throw new Error(`Failed to load AI model: ${error.message}`);
    }
  }

  /**
   * Detect objects in a video frame
   * @async
   * @param {HTMLVideoElement} videoElement - Video element to analyze
   * @param {Object} roiManager - ROI Manager instance (optional)
   * @param {Object} options - Detection options (skipNMS, maxDetections)
   * @returns {Promise<Array>} Array of filtered predictions
   * @throws {Error} If detection fails or model not loaded
   */
  async detectFrame(videoElement, roiManager = null, options = {}) {
    if (!this.isModelLoaded || !this.model) {
      throw new Error('AI model not loaded. Please wait for model to load.');
    }

    if (!videoElement) {
      throw new Error('Video element is required for detection');
    }

    if (this.detectionInProgress) {
      console.warn('Detection already in progress, skipping frame');
      return { predictions: [], fps: 0, detectionTime: 0 };
    }

    try {
      this.detectionInProgress = true;
      const startTime = performance.now();

      // Use higher max detections to catch more people
      // Default to config value or 50 for better detection
      const maxDetections = options.maxDetections || this.config.maxDetections || 50;
      const predictions = await this.model.detect(videoElement, maxDetections);

      const endTime = performance.now();
      const detectionTime = endTime - startTime;
      const fps = Math.round(1000 / detectionTime);

      // Filter predictions with LOWER threshold for people specifically
      const videoWidth = videoElement.videoWidth;
      const videoHeight = videoElement.videoHeight;
      let filtered = this.filterPredictionsEnhanced(
        predictions,
        roiManager,
        videoWidth,
        videoHeight
      );

      // Apply very lenient NMS to keep more valid detections
      // Use 0.3 IoU threshold - only removes very overlapping boxes
      if (!options.skipNMS && this.config.detectPeople) {
        filtered = this.applyNMS(filtered, 0.3);
      }

      this.detectionInProgress = false;

      return {
        predictions: filtered,
        rawPredictions: predictions, // 🧪 Include raw predictions for debug monitoring
        fps: fps,
        detectionTime: detectionTime
      };
    } catch (error) {
      this.detectionInProgress = false;
      throw new Error(`Detection failed: ${error.message}`);
    }
  }

  /**
   * Apply Non-Maximum Suppression to reduce duplicate detections
   * @param {Array} predictions - Array of predictions
   * @param {number} iouThreshold - IoU threshold for overlap (default 0.5)
   * @returns {Array} Filtered predictions with duplicates removed
   */
  applyNMS(predictions, iouThreshold = 0.5) {
    if (!predictions || predictions.length === 0) {
      return predictions;
    }

    // Group by class
    const byClass = {};
    predictions.forEach((pred) => {
      if (!byClass[pred.class]) {
        byClass[pred.class] = [];
      }
      byClass[pred.class].push(pred);
    });

    // Apply NMS per class
    const result = [];
    for (const className in byClass) {
      const classPredictions = byClass[className];

      // Sort by confidence (descending)
      classPredictions.sort((a, b) => b.score - a.score);

      const keep = [];
      const suppressed = new Set();

      for (let i = 0; i < classPredictions.length; i++) {
        if (suppressed.has(i)) continue;

        keep.push(classPredictions[i]);

        // Suppress overlapping boxes
        for (let j = i + 1; j < classPredictions.length; j++) {
          if (suppressed.has(j)) continue;

          const iou = this.calculateIoU(classPredictions[i].bbox, classPredictions[j].bbox);

          if (iou > iouThreshold) {
            suppressed.add(j);
          }
        }
      }

      result.push(...keep);
    }

    return result;
  }

  /**
   * Calculate Intersection over Union (IoU) between two bounding boxes
   * @param {Array} box1 - [x, y, width, height]
   * @param {Array} box2 - [x, y, width, height]
   * @returns {number} IoU value between 0 and 1
   */
  calculateIoU(box1, box2) {
    const [x1, y1, w1, h1] = box1;
    const [x2, y2, w2, h2] = box2;

    // Calculate intersection
    const xLeft = Math.max(x1, x2);
    const yTop = Math.max(y1, y2);
    const xRight = Math.min(x1 + w1, x2 + w2);
    const yBottom = Math.min(y1 + h1, y2 + h2);

    if (xRight < xLeft || yBottom < yTop) {
      return 0.0;
    }

    const intersectionArea = (xRight - xLeft) * (yBottom - yTop);
    const box1Area = w1 * h1;
    const box2Area = w2 * h2;
    const unionArea = box1Area + box2Area - intersectionArea;

    return unionArea > 0 ? intersectionArea / unionArea : 0.0;
  }

  /**
   * Enhanced filter with lower threshold for people to catch more person detections
   * @param {Array} predictions - Raw predictions from model
   * @param {Object} roiManager - ROI Manager instance (optional)
   * @param {number} videoWidth - Video width for zone calculations
   * @param {number} videoHeight - Video height for zone calculations
   * @returns {Array} Filtered predictions
   */
  filterPredictionsEnhanced(predictions, roiManager = null, videoWidth = 0, videoHeight = 0) {
    if (!predictions || !Array.isArray(predictions)) {
      return [];
    }

    // 🧪 TESTING MODE: Log all raw predictions before filtering
    if (window.debugMode && predictions.length > 0) {
      const personPreds = predictions.filter((p) => p.class === 'person');
      if (personPreds.length > 0) {
        console.log(
          '🔍 [TEST MODE] Raw Person Detections:',
          personPreds.map((p) => `${(p.score * 100).toFixed(1)}%`).join(', '),
          `(Total: ${personPreds.length})`
        );
      }
    }

    return predictions.filter((pred) => {
      // Use LOWER confidence threshold for people (0.20 vs 0.5)
      // This helps detect people even in challenging conditions (partial occlusion, distance, angles)
      const isPerson = this.personClass.includes(pred.class);
      const effectiveThreshold = isPerson
        ? this.config.personConfidenceThreshold || 0.2
        : this.config.confidenceThreshold;

      if (pred.score < effectiveThreshold) {
        // 🧪 TESTING MODE: Log rejected detections
        if (window.debugMode && isPerson) {
          console.log(
            `❌ [TEST MODE] Rejected person: ${(pred.score * 100).toFixed(1)}% (threshold: ${(effectiveThreshold * 100).toFixed(0)}%)`
          );
        }
        return false;
      }

      // Exclude problematic classes (e.g., oven misidentifying ATMs)
      if (this.excludedClasses.includes(pred.class)) {
        console.log(`[DetectionEngine] Excluded misidentified class: ${pred.class}`);
        return false;
      }

      // Classify prediction type
      const isVehicle = this.vehicleClasses.includes(pred.class);
      const isAnimal = this.animalClasses.includes(pred.class);
      const isSports = this.sportsClasses.includes(pred.class);
      const isFurniture = this.furnitureClasses.includes(pred.class);
      const isPaymentSystem = this.paymentSystemClasses.includes(pred.class);

      // Apply type filters
      if (isPerson && !this.config.detectPeople) {
        return false;
      }
      if (isVehicle && !this.config.detectVehicles) {
        return false;
      }
      if (isAnimal && !this.config.detectAnimals) {
        return false;
      }
      if (isSports && !this.config.detectSports) {
        return false;
      }
      if (isFurniture && !this.config.detectFurniture) {
        return false;
      }
      if (isPaymentSystem && !this.config.detectPaymentSystems) {
        return false;
      }
      if (
        !isPerson &&
        !isVehicle &&
        !isAnimal &&
        !isSports &&
        !isFurniture &&
        !isPaymentSystem &&
        !this.config.detectObjects
      ) {
        return false;
      }

      // Apply ROI zone filtering if ROI manager is provided and zones exist
      if (roiManager && videoWidth && videoHeight) {
        const zones = roiManager.getEnabledZones();
        if (zones.length > 0) {
          // Convert bbox to normalized coordinates (0-1)
          const [x, y, width, height] = pred.bbox;
          const normalizedBbox = {
            x: x / videoWidth,
            y: y / videoHeight,
            width: width / videoWidth,
            height: height / videoHeight
          };

          // Check if detection intersects with any enabled zone
          const intersectingZones = roiManager.getIntersectingZones(
            normalizedBbox,
            videoWidth,
            videoHeight
          );

          // If no intersecting zones, filter out this detection
          if (intersectingZones.length === 0) {
            return false;
          }

          // Store zone information in prediction for later use
          pred.zones = intersectingZones;
        }
      }

      return true;
    });
  }

  /**
   * Filter predictions based on configuration settings (original method)
   * @param {Array} predictions - Raw predictions from model
   * @param {Object} roiManager - ROI Manager instance (optional)
   * @param {number} videoWidth - Video width for zone calculations
   * @param {number} videoHeight - Video height for zone calculations
   * @returns {Array} Filtered predictions
   */
  filterPredictions(predictions, roiManager = null, videoWidth = 0, videoHeight = 0) {
    if (!predictions || !Array.isArray(predictions)) {
      return [];
    }

    return predictions.filter((pred) => {
      // Check confidence threshold
      if (pred.score < this.config.confidenceThreshold) {
        return false;
      }

      // Exclude problematic classes (e.g., oven misidentifying ATMs)
      if (this.excludedClasses.includes(pred.class)) {
        console.log(`[DetectionEngine] Excluded misidentified class: ${pred.class}`);
        return false;
      }

      // Classify prediction type
      const isPerson = this.personClass.includes(pred.class);
      const isVehicle = this.vehicleClasses.includes(pred.class);
      const isAnimal = this.animalClasses.includes(pred.class);
      const isSports = this.sportsClasses.includes(pred.class);
      const isFurniture = this.furnitureClasses.includes(pred.class);
      const isPaymentSystem = this.paymentSystemClasses.includes(pred.class);

      // Apply type filters
      if (isPerson && !this.config.detectPeople) {
        return false;
      }
      if (isVehicle && !this.config.detectVehicles) {
        return false;
      }
      if (isAnimal && !this.config.detectAnimals) {
        return false;
      }
      if (isSports && !this.config.detectSports) {
        return false;
      }
      if (isFurniture && !this.config.detectFurniture) {
        return false;
      }
      if (isPaymentSystem && !this.config.detectPaymentSystems) {
        return false;
      }
      if (
        !isPerson &&
        !isVehicle &&
        !isAnimal &&
        !isSports &&
        !isFurniture &&
        !isPaymentSystem &&
        !this.config.detectObjects
      ) {
        return false;
      }

      // Apply ROI zone filtering if ROI manager is provided and zones exist
      if (roiManager && videoWidth && videoHeight) {
        const zones = roiManager.getEnabledZones();
        if (zones.length > 0) {
          // Convert bbox to normalized coordinates (0-1)
          const [x, y, width, height] = pred.bbox;
          const normalizedBbox = {
            x: x / videoWidth,
            y: y / videoHeight,
            width: width / videoWidth,
            height: height / videoHeight
          };

          // Check if detection intersects with any enabled zone
          const intersectingZones = roiManager.getIntersectingZones(
            normalizedBbox,
            videoWidth,
            videoHeight
          );

          // If no intersecting zones, filter out this detection
          if (intersectingZones.length === 0) {
            return false;
          }

          // Store zone information in prediction for later use
          pred.zones = intersectingZones;
        }
      }

      return true;
    });
  }

  /**
   * Classify a prediction by its class
   * @param {Object} prediction - Prediction object
   * @returns {string} Category: 'person', 'vehicle', 'animal', 'sports', 'furniture', 'paymentSystem', or 'object'
   */
  classifyPrediction(prediction) {
    if (this.personClass.includes(prediction.class)) {
      return 'person';
    } else if (this.vehicleClasses.includes(prediction.class)) {
      return 'vehicle';
    } else if (this.animalClasses.includes(prediction.class)) {
      return 'animal';
    } else if (this.sportsClasses.includes(prediction.class)) {
      return 'sports';
    } else if (
      this.config.detectPaymentSystems &&
      this.paymentSystemClasses.includes(prediction.class)
    ) {
      return 'paymentSystem';
    } else if (this.furnitureClasses.includes(prediction.class)) {
      return 'furniture';
    } else if (this.paymentSystemClasses.includes(prediction.class)) {
      return 'paymentSystem';
    }
    return 'object';
  }

  /**
   * Count detections by category
   * @param {Array} predictions - Array of predictions
   * @returns {Object} Counts by category
   */
  countByCategory(predictions) {
    const counts = {
      people: 0,
      vehicles: 0,
      animals: 0,
      sports: 0,
      furniture: 0,
      paymentSystems: 0,
      objects: 0,
      total: 0
    };

    if (!predictions || !Array.isArray(predictions)) {
      return counts;
    }

    predictions.forEach((pred) => {
      const category = this.classifyPrediction(pred);
      counts.total++;

      switch (category) {
        case 'person':
          counts.people++;
          break;
        case 'vehicle':
          counts.vehicles++;
          break;
        case 'animal':
          counts.animals++;
          break;
        case 'sports':
          counts.sports++;
          break;
        case 'furniture':
          counts.furniture++;
          break;
        case 'paymentSystem':
          counts.paymentSystems++;
          break;
        case 'object':
          counts.objects++;
          break;
      }
    });

    return counts;
  }

  /**
   * Update detection configuration
   * @param {Object} newConfig - New configuration values
   */
  updateConfig(newConfig) {
    this.config = {
      ...this.config,
      ...newConfig
    };
  }

  /**
   * Get current configuration
   * @returns {Object} Current configuration
   */
  getConfig() {
    return { ...this.config };
  }

  /**
   * Check if model is ready for detection
   * @returns {boolean} True if model is loaded and ready
   */
  isReady() {
    return this.isModelLoaded && this.model !== null;
  }

  /**
   * Get model information
   * @returns {Object} Model information
   */
  getModelInfo() {
    return {
      loaded: this.isModelLoaded,
      modelType: 'COCO-SSD',
      supportedClasses: 80,
      vehicleClasses: this.vehicleClasses,
      personClass: this.personClass
    };
  }

  /**
   * Dispose of the model and free memory
   */
  dispose() {
    if (this.model) {
      // TensorFlow.js models don't have a dispose method, but we can clear the reference
      this.model = null;
      this.isModelLoaded = false;
      console.log('Detection engine disposed');
    }
  }
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
  module.exports = DetectionEngine;
}
