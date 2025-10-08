# POS Simulation System - Requirements Document

## 50 Camera Deployment Specification

**Document Version:** 1.0  
**Date:** October 8, 2025  
**Project:** POS-Sim-UI v2.0.0 Scaling Initiative  
**Target:** 50 Camera Multi-Vertical Deployment

---

## Executive Summary

This document outlines the system requirements for scaling the POS Simulation System from 16 cameras to 50 cameras across Banking, QSR, and Retail verticals. The analysis is based on **720p resolution at 5 FPS** video specifications, resulting in significantly lower hardware requirements than traditional high-framerate surveillance systems.

**Key Finding:** Current hardware may be sufficient for 50-camera deployment with minimal upgrades.

---

## Current System Analysis

### Existing Infrastructure

- **Active Cameras:** 16 (6 Banking + 4 QSR + 6 Retail)
- **MediaMTX Instances:** 1 (Port 8554)
- **RTSP Streaming:** 720p @ 5 FPS
- **Transaction Processing:** 3 verticals → 192.168.1.53:1003
- **Protection Status:** ✅ VM overload protection implemented

### Performance Baseline

- **CPU Usage:** ~15% (16 cameras × 0.4% + overhead)
- **RAM Usage:** ~4GB actual
- **Network Usage:** ~5 Mbps
- **Storage Rate:** ~50GB/day

---

## Target System Specifications

### Scale Factor Analysis

- **Target Cameras:** 50 (3.1x increase)
- **Distribution:** Banking (20), QSR (15), Retail (15)
- **Growth Strategy:** Gradual scaling over 4 weeks

---

## Hardware Requirements

### CPU Specifications

**Requirement Analysis:**

- RTSP Streaming: 20% (50 cameras × 0.4%)
- Transaction Processing: 3% (3 verticals × 1%)
- Operating System: 10% overhead
- **Total CPU Load:** 33%

**Recommended Specifications:**

- **Minimum:** 4 cores (Intel i5-10400 or AMD Ryzen 5 3600)
- **Recommended:** 6 cores (Intel i5-12400 or AMD Ryzen 5 5600)
- **Optimal:** 8 cores (Intel i7-12700 or AMD Ryzen 7 5700X)
- **Target Utilization:** 70% maximum under peak load

### Memory (RAM) Specifications

**Requirement Analysis:**

- RTSP Streaming: 0.7GB (50 cameras × 15MB)
- Transaction Processing: 30MB (3 verticals × 10MB)
- Operating System: 4GB
- Python/FastAPI Runtime: 2GB
- **Total RAM Usage:** 6.8GB

**Recommended Specifications:**

- **Minimum:** 8GB DDR4
- **Recommended:** 16GB DDR4-3200
- **Optimal:** 32GB DDR4-3200 (future expansion)

### Storage Specifications

**Requirement Analysis (720p @ 5fps H.264):**

- Bitrate per camera: 0.3 Mbps
- Storage per camera/hour: 135MB
- 50 cameras/day: 158GB
- Weekly storage: 1,107GB
- **4-week retention:** 4,430GB

**Recommended Specifications:**

- **Primary Storage:** 5TB HDD (7200 RPM minimum)
- **System Storage:** 500GB NVMe SSD (OS and applications)
- **Backup Strategy:** External or cloud backup recommended
- **RAID Configuration:** RAID 1 for redundancy (optional)

### Network Requirements

**Bandwidth Analysis:**

- RTSP Streaming: 15 Mbps (50 cameras × 0.3 Mbps)
- Transaction Data: <0.1 Mbps
- Web Interface: 1-2 Mbps
- **Total Bandwidth:** ~17 Mbps

**Recommended Specifications:**

- **Minimum:** 50 Mbps dedicated connection
- **Recommended:** 100 Mbps (standard broadband)
- **Infrastructure:** Gigabit Ethernet internal network
- **QoS:** Configure RTSP traffic prioritization

---

## Software Architecture

### MediaMTX Configuration

**Current:** Single instance (Port 8554)

**Recommended Scaling Options:**

1. **Option A:** Single instance (sufficient for 50 cameras)
2. **Option B:** Dual instances for redundancy (25 cameras each)
3. **Option C:** Triple instances by vertical (Banking 8554, QSR 8555, Retail 8556)

**Selected Approach:** Option B (Dual instances)

- Primary: Port 8554 (25 cameras)
- Secondary: Port 8555 (25 cameras)
- Load balancing and failover capability

### Transaction Processing

**Current Status:** ✅ VM Protection Implemented

- Rate limiting active
- Automatic throttling prevents overload
- Real-time monitoring via `/api/verticals/vm-protection/status`

**Scaling Considerations:**

- Banking: 7-minute intervals (420s)
- QSR: 6-minute intervals (360s)
- Retail: 5-minute intervals (300s)
- Peak multipliers disabled (1.0x)

### Database and Storage Management

**Configuration:**

- Video retention: 4 weeks
- Transaction logs: Permanent retention
- Automated cleanup processes
- Monitoring and alerting for storage thresholds

---

## Deployment Strategy

### Phase 1: Infrastructure Preparation (Week 1)

- [ ] Procure required hardware upgrades
- [ ] Configure dual MediaMTX instances
- [ ] Set up storage infrastructure
- [ ] Implement network QoS policies
- [ ] Test VM protection under increased load

### Phase 2: Gradual Scaling (Week 2-3)

- [ ] Scale to 25 cameras (monitor performance)
- [ ] Validate transaction processing stability
- [ ] Monitor storage usage patterns
- [ ] Adjust configuration as needed

### Phase 3: Full Deployment (Week 4)

- [ ] Scale to full 50 cameras
- [ ] Implement comprehensive monitoring
- [ ] Document final configuration
- [ ] Establish maintenance procedures

---

## Cost Analysis

### Hardware Investment

| Component | Current  | Recommended    | Cost Range     |
| --------- | -------- | -------------- | -------------- |
| CPU       | Existing | 6-core upgrade | $200-300       |
| RAM       | Existing | 16GB upgrade   | $100-150       |
| Storage   | Existing | 5TB HDD        | $300-400       |
| Network   | Existing | Managed switch | $100-200       |
| **Total** | -        | **Hardware**   | **$700-1,050** |

### Operational Costs

- **Power Consumption:** ~200W system draw
- **Monthly Electricity:** ~$25-30 (@$0.12/kWh)
- **Network Bandwidth:** Covered by existing connection
- **Maintenance:** 4-8 hours/month

### Cost Comparison

- **Original Estimate (1080p@30fps):** $2,500-3,000
- **Corrected Estimate (720p@5fps):** $700-1,050
- **Cost Savings:** $1,800-2,000 (60-70% reduction)

---

## Performance Monitoring

### Key Performance Indicators (KPIs)

1. **CPU Utilization:** Target <70% under peak load
2. **Memory Usage:** Monitor for memory leaks
3. **Network Bandwidth:** Track RTSP stream stability
4. **Storage Growth:** 158GB/day expected
5. **Transaction Success Rate:** >99.5% delivery to recorder

### Monitoring Tools

- **System Metrics:** Built-in performance counters
- **Application Monitoring:** FastAPI metrics endpoint
- **VM Protection:** `/api/verticals/vm-protection/status`
- **Storage Monitoring:** Automated alerts at 80% capacity
- **Network Monitoring:** RTSP stream health checks

---

## Risk Assessment and Mitigation

### Technical Risks

| Risk               | Probability | Impact | Mitigation                                  |
| ------------------ | ----------- | ------ | ------------------------------------------- |
| CPU Overload       | Low         | High   | Incremental scaling, performance monitoring |
| Storage Overflow   | Medium      | High   | Automated cleanup, capacity alerts          |
| Network Congestion | Low         | Medium | QoS configuration, bandwidth monitoring     |
| MediaMTX Failure   | Medium      | High   | Dual-instance configuration                 |
| VM Overload        | Low         | High   | ✅ Protection system implemented            |

### Operational Risks

| Risk             | Probability | Impact | Mitigation                          |
| ---------------- | ----------- | ------ | ----------------------------------- |
| Hardware Failure | Medium      | High   | RAID configuration, backup hardware |
| Power Outage     | Low         | High   | UPS system recommendation           |
| Network Outage   | Low         | Medium | Redundant network connections       |
| Data Loss        | Low         | High   | Automated backup procedures         |

---

## Success Criteria

### Technical Objectives

- [ ] 50 cameras streaming simultaneously at 720p@5fps
- [ ] CPU utilization <70% under peak load
- [ ] Memory utilization <12GB
- [ ] Network utilization <20 Mbps
- [ ] Storage growth rate <200GB/day
- [ ] Transaction delivery success rate >99.5%

### Operational Objectives

- [ ] System availability >99.9%
- [ ] Automated monitoring and alerting functional
- [ ] Documentation complete and accessible
- [ ] Staff trained on new procedures
- [ ] Backup and recovery procedures tested

---

## Maintenance and Support

### Regular Maintenance Schedule

- **Daily:** Automated health checks
- **Weekly:** Storage cleanup and optimization
- **Monthly:** Performance analysis and reporting
- **Quarterly:** Hardware health assessment
- **Annually:** System architecture review

### Support Contacts

- **Primary:** System Administrator
- **Secondary:** Development Team
- **Emergency:** 24/7 monitoring service (if implemented)

### Documentation Requirements

- [ ] System configuration documentation
- [ ] Troubleshooting procedures
- [ ] Performance baseline establishment
- [ ] Change management procedures

---

## Conclusion

The scaling of the POS Simulation System to 50 cameras is technically feasible with minimal hardware investment due to the efficient 720p@5fps video specifications. The critical VM protection system is already implemented, addressing the primary risk factor.

**Recommendation:** Proceed with gradual deployment starting with existing hardware, implementing upgrades only as performance monitoring indicates necessity.

**Next Steps:**

1. Approve hardware procurement budget ($700-1,050)
2. Schedule Phase 1 implementation
3. Establish monitoring procedures
4. Begin gradual scaling process

---

**Document Prepared By:** GitHub Copilot  
**Review Status:** Ready for approval  
**Implementation Timeline:** 4 weeks from approval
