'use client';

import { useState, useCallback } from 'react';
import { DottedSurface } from '@/components/ui/dotted-surface';
import { EntropyDashboard } from '@/components/entropy-dashboard';
import { DataInput, AnalysisData } from '@/components/data-input';
import { TrendVisualization } from '@/components/trend-visualization';
import { AnalysisSummary } from '@/components/analysis-summary';
import { cn } from '@/lib/utils';

interface AnalysisResult {
  metadata: {
    platform: string;
    post_count: number;
    date_range?: {
      start: string;
      end: string;
    };
  };
  metrics: {
    hour_entropy: {
      value: number | null;
      suppressed: boolean;
      warning?: string;
    };
    day_entropy: {
      value: number | null;
      suppressed: boolean;
      warning?: string;
    };
    interval_variance: {
      value: number | null;
      suppressed: boolean;
      warning?: string;
    };
    repetition_density: {
      value: number | null;
      suppressed: boolean;
      warning?: string;
    };
  };
  trends: {
    hour_entropy_trend: Array<{
      window_start: string;
      window_end: string;
      value: number;
      sample_size: number;
    }>;
    variance_trend: Array<{
      window_start: string;
      window_end: string;
      value: number;
      sample_size: number;
    }>;
  };
}

// Client-side entropy calculation (mirrors the Python implementation)
function calculateEntropy(values: number[], numBuckets: number): number {
  const counts = new Map<number, number>();
  values.forEach(v => {
    counts.set(v, (counts.get(v) || 0) + 1);
  });

  let entropy = 0;
  const total = values.length;
  counts.forEach(count => {
    if (count > 0) {
      const p = count / total;
      entropy -= p * Math.log2(p);
    }
  });

  return entropy;
}

function calculateMetrics(data: AnalysisData): AnalysisResult {
  const timestamps = data.records.map(r => new Date(r.timestamp));
  const n = timestamps.length;

  // Sort chronologically
  timestamps.sort((a, b) => a.getTime() - b.getTime());

  // Hour entropy
  const hours = timestamps.map(t => t.getUTCHours());
  const hourEntropy = n >= 7 ? calculateEntropy(hours, 24) : null;

  // Day entropy
  const days = timestamps.map(t => t.getUTCDay());
  const dayEntropy = n >= 7 ? calculateEntropy(days, 7) : null;

  // Interval variance
  let intervalVariance: number | null = null;
  if (n >= 3) {
    const intervals: number[] = [];
    for (let i = 1; i < timestamps.length; i++) {
      const hours = (timestamps[i].getTime() - timestamps[i - 1].getTime()) / (1000 * 60 * 60);
      intervals.push(hours);
    }
    const mean = intervals.reduce((a, b) => a + b, 0) / intervals.length;
    const variance = intervals.reduce((acc, v) => acc + Math.pow(v - mean, 2), 0) / (intervals.length - 1);
    intervalVariance = variance;
  }

  // Repetition density
  let repetitionDensity: number | null = null;
  if (n >= 2) {
    const slots = new Set<string>();
    timestamps.forEach(t => {
      slots.add(`${t.getUTCHours()}:${t.getUTCMinutes()}`);
    });
    repetitionDensity = 1 - (slots.size / n);
  }

  // Rolling window trend (simplified)
  const windowSize = 20;
  const step = 5;
  const hourEntropyTrend: AnalysisResult['trends']['hour_entropy_trend'] = [];
  const varianceTrend: AnalysisResult['trends']['variance_trend'] = [];

  if (n >= windowSize) {
    for (let i = 0; i <= n - windowSize; i += step) {
      const window = timestamps.slice(i, i + windowSize);
      const windowHours = window.map(t => t.getUTCHours());
      const entropy = calculateEntropy(windowHours, 24);

      hourEntropyTrend.push({
        window_start: window[0].toISOString(),
        window_end: window[window.length - 1].toISOString(),
        value: entropy,
        sample_size: window.length,
      });

      // Variance for this window
      const intervals: number[] = [];
      for (let j = 1; j < window.length; j++) {
        intervals.push((window[j].getTime() - window[j - 1].getTime()) / (1000 * 60 * 60));
      }
      if (intervals.length >= 2) {
        const mean = intervals.reduce((a, b) => a + b, 0) / intervals.length;
        const variance = intervals.reduce((acc, v) => acc + Math.pow(v - mean, 2), 0) / (intervals.length - 1);
        varianceTrend.push({
          window_start: window[0].toISOString(),
          window_end: window[window.length - 1].toISOString(),
          value: variance,
          sample_size: window.length,
        });
      }
    }
  }

  return {
    metadata: {
      platform: data.platform,
      post_count: n,
      date_range: n > 0 ? {
        start: timestamps[0].toISOString(),
        end: timestamps[n - 1].toISOString(),
      } : undefined,
    },
    metrics: {
      hour_entropy: {
        value: hourEntropy,
        suppressed: n < 7,
        warning: n < 24 ? `Sample size (${n}) below recommended (24)` : undefined,
      },
      day_entropy: {
        value: dayEntropy,
        suppressed: n < 7,
        warning: n < 14 ? `Sample size (${n}) below recommended (14)` : undefined,
      },
      interval_variance: {
        value: intervalVariance,
        suppressed: n < 3,
        warning: n < 10 ? `Sample size (${n}) below recommended (10)` : undefined,
      },
      repetition_density: {
        value: repetitionDensity,
        suppressed: n < 2,
      },
    },
    trends: {
      hour_entropy_trend: hourEntropyTrend,
      variance_trend: varianceTrend,
    },
  };
}

export default function Home() {
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  const handleAnalyze = useCallback((data: AnalysisData) => {
    setIsLoading(true);

    // Simulate async processing
    setTimeout(() => {
      const metrics = calculateMetrics(data);
      setResult(metrics);
      setIsLoading(false);
    }, 500);
  }, []);

  return (
    <DottedSurface>
      <main className="relative z-10 min-h-screen p-4 md:p-8 lg:p-12">
        <div className="max-w-6xl mx-auto space-y-8">
          {/* Data Input */}
          <DataInput
            onAnalyze={handleAnalyze}
            isLoading={isLoading}
          />

          {/* Results */}
          {result && (
            <div className="space-y-8 animate-in fade-in slide-in-from-bottom-4 duration-500">
              {/* Dashboard */}
              <EntropyDashboard
                metrics={result.metrics}
                metadata={result.metadata}
              />

              {/* Trends */}
              <TrendVisualization
                hourEntropyTrend={result.trends.hour_entropy_trend}
                varianceTrend={result.trends.variance_trend}
              />

              {/* Summary & Conclusion */}
              <AnalysisSummary
                metrics={result.metrics}
                metadata={result.metadata}
                trends={result.trends}
              />

              {/* Raw JSON */}
              <details className="group">
                <summary className="cursor-pointer text-white/40 hover:text-white/60 transition-colors text-sm flex items-center gap-2">
                  <span className="group-open:rotate-90 transition-transform">▶</span>
                  View Raw JSON Output
                </summary>
                <pre className="mt-4 p-4 rounded-xl bg-black/30 border border-white/10 text-xs text-white/60 overflow-x-auto font-mono">
                  {JSON.stringify(result, null, 2)}
                </pre>
              </details>
            </div>
          )}

          {/* Empty state */}
          {!result && !isLoading && (
            <div className="text-center py-20 text-white/30">
              <p className="text-lg">Generate sample data to begin analysis</p>
              <p className="text-sm mt-2">Configure parameters above and click &quot;Generate &amp; Analyze&quot;</p>
            </div>
          )}
        </div>
      </main>
    </DottedSurface>
  );
}
