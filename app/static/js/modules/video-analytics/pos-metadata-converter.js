/**
 * POSMetadataConverter
 * Converts Video Analytics detection data to POS Simulator metadata format
 *
 * This module enables seamless integration between the Video Analytics System
 * and POS Simulator by converting person detection data into transaction cues.
 */
class POSMetadataConverter {
  constructor(verticalType = 'retail') {
    // Vertical-specific defaults for different business types
    this.verticalDefaults = {
      banking: {
        transactionType: 'withdrawal',
        minSeparation: 10.0, // seconds
        paymentMethod: 'Cash',
        description: 'Banking transaction'
      },
      retail: {
        transactionType: 'purchase',
        minSeparation: 5.0,
        paymentMethod: 'Credit',
        description: 'Retail purchase'
      },
      qsr: {
        transactionType: 'purchase',
        minSeparation: 3.0,
        paymentMethod: 'Cash',
        description: 'QSR order'
      }
    };

    this.vertical = this.verticalDefaults[verticalType] || this.verticalDefaults.retail;
  }

  /**
   * Main conversion method
   * @param {Object} analyticsData - Video analytics detection JSON
   * @param {string} videoFileName - Name of video file
   * @param {Object} options - Optional overrides
   * @returns {Object} POS Simulator metadata
   */
  convertToPOSMetadata(analyticsData, videoFileName, options = {}) {
    const minSeparation = options.minSeparation || this.vertical.minSeparation;
    const minPeople = options.minPeople || 1;
    const confidenceThreshold = options.confidenceThreshold || 0.6;

    // Step 1: Extract person detections
    const detections = this._extractPersonDetections(
      analyticsData.detections || [],
      minPeople,
      confidenceThreshold
    );

    // Step 2: Generate transaction cues with separation filter
    const transactionCues = this._generateTransactionCues(detections, minSeparation);

    // Step 3: Calculate statistics for description
    const stats = this._calculateStatistics(analyticsData, transactionCues);

    // Step 4: Build POS metadata structure
    return {
      video_file: videoFileName,
      duration: analyticsData.videoDuration || 0,
      fps: 30.0,
      sync_mode: 'cues',
      transaction_cues: transactionCues,
      random_interval: 30.0,
      description: this._generateDescription(stats),
      generation_info: {
        generated_at: new Date().toISOString(),
        source: 'video-analytics-system',
        vertical_type: this._getVerticalTypeName(),
        conversion_settings: {
          min_separation: minSeparation,
          min_people: minPeople,
          transaction_type: this.vertical.transactionType,
          payment_method: this.vertical.paymentMethod
        }
      }
    };
  }

  /**
   * Extract person detections with confidence filtering
   * @private
   */
  _extractPersonDetections(detections, minPeople, confidenceThreshold) {
    return detections
      .map((detection) => {
        // Filter for person class predictions that meet confidence threshold
        const people = detection.predictions.filter(
          (p) => p.class === 'person' && p.score >= confidenceThreshold
        );

        // Skip if doesn't meet minimum people requirement
        if (people.length < minPeople) return null;

        return {
          timestamp: detection.timestamp,
          peopleCount: people.length,
          maxConfidence: Math.max(...people.map((p) => p.score)),
          avgConfidence: people.reduce((sum, p) => sum + p.score, 0) / people.length
        };
      })
      .filter((d) => d !== null);
  }

  /**
   * Generate transaction cues with minimum separation enforcement
   * @private
   */
  _generateTransactionCues(detections, minSeparation) {
    const cues = [];
    let lastTimestamp = -minSeparation;

    for (const detection of detections) {
      // Check if enough time has passed since last cue
      if (detection.timestamp - lastTimestamp >= minSeparation) {
        cues.push({
          timestamp: parseFloat(detection.timestamp.toFixed(2)),
          transaction_type: this.vertical.transactionType,
          terminal_id: null,
          items: null,
          payment_method: this.vertical.paymentMethod,
          amount_range: null,
          description: `${detection.peopleCount} person(s) detected (confidence: ${detection.maxConfidence.toFixed(2)})`
        });
        lastTimestamp = detection.timestamp;
      }
    }

    return cues;
  }

  /**
   * Calculate statistics for the conversion
   * @private
   */
  _calculateStatistics(analyticsData, transactionCues) {
    const duration = analyticsData.videoDuration || 0;
    const frames = analyticsData.totalFrames || 0;
    const totalDetections = analyticsData.detections?.length || 0;
    const cueCount = transactionCues.length;

    // Calculate average separation between cues
    let avgSeparation = 0;
    if (cueCount > 1) {
      const separations = [];
      for (let i = 1; i < cueCount; i++) {
        separations.push(transactionCues[i].timestamp - transactionCues[i - 1].timestamp);
      }
      avgSeparation = separations.reduce((a, b) => a + b, 0) / separations.length;
    }

    return {
      duration,
      frames,
      totalDetections,
      cueCount,
      avgSeparation
    };
  }

  /**
   * Generate human-readable description
   * @private
   */
  _generateDescription(stats) {
    return (
      `Auto-generated from video analytics | ${stats.cueCount} transaction cues | ` +
      `Video: ${stats.duration.toFixed(1)}s (${stats.frames} frames) | ` +
      `${stats.totalDetections} total person detections`
    );
  }

  /**
   * Get vertical type name from transaction type
   * @private
   */
  _getVerticalTypeName() {
    if (this.vertical.transactionType === 'withdrawal') return 'banking';
    if (this.vertical.minSeparation <= 3) return 'qsr';
    return 'retail';
  }

  /**
   * Validate analytics data before conversion
   * @param {Object} analyticsData - Video analytics data
   * @returns {Object} Validation result with isValid flag and error message
   */
  validateData(analyticsData) {
    if (!analyticsData) {
      return { isValid: false, error: 'No analytics data provided' };
    }

    if (!analyticsData.detections || analyticsData.detections.length === 0) {
      return { isValid: false, error: 'No detections found in analytics data' };
    }

    // Check if any person detections exist
    const hasPersonDetections = analyticsData.detections.some(
      (d) => d.predictions && d.predictions.some((p) => p.class === 'person')
    );

    if (!hasPersonDetections) {
      return {
        isValid: false,
        error: 'No person detections found. Enable "Detect People" and run analysis.'
      };
    }

    return { isValid: true };
  }
}

// Export for use in modules or browser
if (typeof module !== 'undefined' && module.exports) {
  module.exports = POSMetadataConverter;
}
