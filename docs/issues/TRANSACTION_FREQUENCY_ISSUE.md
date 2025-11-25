# Transaction Frequency Issue - CRITICAL

## Problem

Transaction generation rate is **10x too high**. System generated 27,000 transactions over ~38 hours (Friday night to Sunday 12:00:01), but requirement is only 2,700 transactions per month.

## Current vs Required Rate

### Current Performance

- **Total Generated**: 27,000 transactions
- **Duration**: ~38 hours (1.58 days)
- **Rate**: 17,088 transactions/day
- **Monthly Projection**: 512,658 transactions/month

### Required Performance

- **Target**: 2,700 transactions/month
- **Daily Rate Needed**: 90 transactions/day
- **Reduction Factor**: Need to reduce by **190x** (from 17,088 to 90 per day)

## Impact

- Database bloating with unnecessary test data
- Difficult to review/analyze transactions
- Performance degradation with large datasets
- Unrealistic transaction volumes for testing

## Investigation Needed

1. **Check Current Frequency Settings**:

   - Default transaction frequency per terminal
   - Number of active terminals
   - Transaction mode (random vs scheduled)

2. **Calculate Correct Settings**:

   - If 6 retail terminals are running 24/7: 90 trans/day ÷ 6 terminals = 15 trans/day per terminal
   - 15 trans/day = 1 transaction every 96 minutes (1.6 hours)
   - Current setting likely: 1 transaction every 30-60 seconds

3. **Adjustable Parameters**:
   - Transaction frequency (seconds between transactions)
   - Terminal operating hours (don't run 24/7)
   - Number of active terminals
   - Transaction randomization range

## Recommended Solution

### Option 1: Increase Transaction Interval

Change from ~30 seconds to **1-2 hours between transactions** per terminal.

### Option 2: Limit Operating Hours

Run terminals only during business hours (8 AM - 10 PM = 14 hours/day)

- 90 trans/day ÷ 6 terminals ÷ 14 hours = ~1 trans/hour per terminal

### Option 3: Reduce Active Terminals

Run fewer terminals simultaneously to reach target volume.

### Option 4: Scheduled Waves

Generate transactions in realistic waves during peak hours instead of continuous generation.

## Files to Check

- `app/services/transaction_generator.py` - Transaction frequency settings
- `app/services/vertical_manager.py` - Default frequency configuration
- `data/verticals/*/config.json` - Per-vertical frequency settings
- Terminal configuration - Individual terminal transaction frequency
- Automation settings - Schedule-based transaction control

## Date Created

2025-11-24

## Priority

**CRITICAL** - System unusable for realistic testing at current rate

## Status

OPEN - Needs investigation of current frequency settings and configuration options
