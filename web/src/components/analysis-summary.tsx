'use client';

import { cn } from '@/lib/utils';
import { FileText, TrendingUp, TrendingDown, Minus } from 'lucide-react';

interface AnalysisSummaryProps {
    metrics: {
        hour_entropy: { value: number | null; suppressed: boolean };
        day_entropy: { value: number | null; suppressed: boolean };
        interval_variance: { value: number | null; suppressed: boolean };
        repetition_density: { value: number | null; suppressed: boolean };
    };
    metadata: {
        post_count: number;
        platform: string;
        date_range?: { start: string; end: string };
    };
    trends?: {
        hour_entropy_trend: Array<{ value: number }>;
        variance_trend: Array<{ value: number }>;
    };
    className?: string;
}

// Descriptive thresholds (NOT judgments)
function describeHourEntropy(value: number | null, max: number = 4.585): string {
    if (value === null) return 'Insufficient data to calculate.';
    const ratio = value / max;
    if (ratio > 0.8) return 'Posts are spread across many different hours throughout the day.';
    if (ratio > 0.5) return 'Posts occur across a moderate range of hours.';
    if (ratio > 0.2) return 'Posting is concentrated within a limited set of hours.';
    return 'Posting is highly concentrated in very few hours.';
}

function describeDayEntropy(value: number | null, max: number = 2.807): string {
    if (value === null) return 'Insufficient data to calculate.';
    const ratio = value / max;
    if (ratio > 0.8) return 'Posts are distributed across most days of the week.';
    if (ratio > 0.5) return 'Posts occur on several but not all days.';
    if (ratio > 0.2) return 'Posting is concentrated on specific days.';
    return 'Posting occurs on very few days of the week.';
}

function describeVariance(value: number | null): string {
    if (value === null) return 'Insufficient data to calculate.';
    const stdDev = Math.sqrt(value);
    if (stdDev < 6) return 'Time gaps between posts are highly consistent (within a few hours).';
    if (stdDev < 24) return 'Time gaps between posts vary moderately (within about a day).';
    if (stdDev < 72) return 'Time gaps between posts vary considerably (multi-day variation).';
    return 'Time gaps between posts are highly irregular.';
}

function describeRepetition(value: number | null): string {
    if (value === null) return 'Insufficient data to calculate.';
    if (value > 0.7) return 'Many posts occur at the same time slots (high scheduling repetition).';
    if (value > 0.4) return 'Some posts recur at similar time slots.';
    if (value > 0.1) return 'Posts generally occur at varied time slots.';
    return 'Posts occur at mostly unique time slots.';
}

function describeTrend(data: Array<{ value: number }>): { direction: 'up' | 'down' | 'stable'; percent: number } {
    if (data.length < 2) return { direction: 'stable', percent: 0 };
    const first = data[0].value;
    const last = data[data.length - 1].value;
    const percent = ((last - first) / first) * 100;
    if (percent > 10) return { direction: 'up', percent };
    if (percent < -10) return { direction: 'down', percent };
    return { direction: 'stable', percent };
}

export function AnalysisSummary({ metrics, metadata, trends, className }: AnalysisSummaryProps) {
    const { hour_entropy, day_entropy, interval_variance, repetition_density } = metrics;

    // Calculate date span
    let daySpan = 0;
    if (metadata.date_range) {
        const start = new Date(metadata.date_range.start);
        const end = new Date(metadata.date_range.end);
        daySpan = Math.round((end.getTime() - start.getTime()) / (1000 * 60 * 60 * 24));
    }

    // Trend analysis
    const hourTrend = trends?.hour_entropy_trend ? describeTrend(trends.hour_entropy_trend) : null;
    const varianceTrend = trends?.variance_trend ? describeTrend(trends.variance_trend) : null;

    // Build conclusion
    const conclusionParts: string[] = [];

    if (!hour_entropy.suppressed && hour_entropy.value !== null) {
        const ratio = hour_entropy.value / 4.585;
        if (ratio > 0.7) {
            conclusionParts.push('posting times are varied');
        } else if (ratio < 0.3) {
            conclusionParts.push('posting times are concentrated');
        }
    }

    if (!repetition_density.suppressed && repetition_density.value !== null) {
        if (repetition_density.value > 0.5) {
            conclusionParts.push('with recurring time slot patterns');
        } else if (repetition_density.value < 0.2) {
            conclusionParts.push('with unique time slots');
        }
    }

    if (!interval_variance.suppressed && interval_variance.value !== null) {
        const stdDev = Math.sqrt(interval_variance.value);
        if (stdDev < 12) {
            conclusionParts.push('consistent posting intervals');
        } else if (stdDev > 48) {
            conclusionParts.push('irregular posting intervals');
        }
    }

    return (
        <div className={cn(
            'rounded-2xl border border-white/10 bg-gradient-to-br from-white/10 to-white/5',
            'backdrop-blur-xl p-6 space-y-6',
            className
        )}>
            <h2 className="text-xl font-semibold text-white/90 flex items-center gap-2">
                <FileText className="w-5 h-5 text-cyan-400" />
                Analysis Summary
            </h2>

            {/* Data Overview */}
            <div className="bg-white/5 rounded-xl p-4 space-y-2">
                <h3 className="text-sm font-medium text-white/70">Data Overview</h3>
                <p className="text-white/60 text-sm leading-relaxed">
                    Analyzed <span className="text-cyan-400 font-semibold">{metadata.post_count} posts</span> on{' '}
                    <span className="text-purple-400 font-semibold">{metadata.platform}</span>
                    {daySpan > 0 && (
                        <> spanning <span className="text-pink-400 font-semibold">{daySpan} days</span></>
                    )}
                    {metadata.date_range && (
                        <> ({metadata.date_range.start.slice(0, 10)} to {metadata.date_range.end.slice(0, 10)})</>
                    )}.
                </p>
            </div>

            {/* Metric Descriptions */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="bg-white/5 rounded-xl p-4">
                    <h4 className="text-cyan-400 font-medium text-sm mb-2">Hour Distribution</h4>
                    <p className="text-white/50 text-sm">{describeHourEntropy(hour_entropy.value)}</p>
                    {hour_entropy.value !== null && (
                        <p className="text-white/30 text-xs mt-1">
                            Entropy: {hour_entropy.value.toFixed(2)} / 4.58 bits
                        </p>
                    )}
                </div>

                <div className="bg-white/5 rounded-xl p-4">
                    <h4 className="text-purple-400 font-medium text-sm mb-2">Day Distribution</h4>
                    <p className="text-white/50 text-sm">{describeDayEntropy(day_entropy.value)}</p>
                    {day_entropy.value !== null && (
                        <p className="text-white/30 text-xs mt-1">
                            Entropy: {day_entropy.value.toFixed(2)} / 2.81 bits
                        </p>
                    )}
                </div>

                <div className="bg-white/5 rounded-xl p-4">
                    <h4 className="text-pink-400 font-medium text-sm mb-2">Posting Intervals</h4>
                    <p className="text-white/50 text-sm">{describeVariance(interval_variance.value)}</p>
                    {interval_variance.value !== null && (
                        <p className="text-white/30 text-xs mt-1">
                            Std Dev: {Math.sqrt(interval_variance.value).toFixed(1)} hours
                        </p>
                    )}
                </div>

                <div className="bg-white/5 rounded-xl p-4">
                    <h4 className="text-amber-400 font-medium text-sm mb-2">Time Slot Repetition</h4>
                    <p className="text-white/50 text-sm">{describeRepetition(repetition_density.value)}</p>
                    {repetition_density.value !== null && (
                        <p className="text-white/30 text-xs mt-1">
                            Density: {(repetition_density.value * 100).toFixed(0)}%
                        </p>
                    )}
                </div>
            </div>

            {/* Trend Summary */}
            {(hourTrend || varianceTrend) && (
                <div className="bg-white/5 rounded-xl p-4 space-y-2">
                    <h3 className="text-sm font-medium text-white/70">Trend Observations</h3>
                    <div className="flex flex-wrap gap-4 text-sm">
                        {hourTrend && (
                            <div className="flex items-center gap-2">
                                {hourTrend.direction === 'up' && <TrendingUp className="w-4 h-4 text-green-400" />}
                                {hourTrend.direction === 'down' && <TrendingDown className="w-4 h-4 text-red-400" />}
                                {hourTrend.direction === 'stable' && <Minus className="w-4 h-4 text-white/40" />}
                                <span className="text-white/50">
                                    Hour entropy {hourTrend.direction === 'up' ? 'increased' : hourTrend.direction === 'down' ? 'decreased' : 'remained stable'}
                                    {hourTrend.percent !== 0 && ` (${hourTrend.percent > 0 ? '+' : ''}${hourTrend.percent.toFixed(0)}%)`}
                                </span>
                            </div>
                        )}
                        {varianceTrend && (
                            <div className="flex items-center gap-2">
                                {varianceTrend.direction === 'up' && <TrendingUp className="w-4 h-4 text-amber-400" />}
                                {varianceTrend.direction === 'down' && <TrendingDown className="w-4 h-4 text-blue-400" />}
                                {varianceTrend.direction === 'stable' && <Minus className="w-4 h-4 text-white/40" />}
                                <span className="text-white/50">
                                    Interval variance {varianceTrend.direction === 'up' ? 'increased' : varianceTrend.direction === 'down' ? 'decreased' : 'remained stable'}
                                </span>
                            </div>
                        )}
                    </div>
                </div>
            )}

            {/* Conclusion */}
            <div className="border-t border-white/10 pt-4">
                <h3 className="text-sm font-medium text-white/70 mb-2">Conclusion</h3>
                <p className="text-white/60 text-sm leading-relaxed">
                    {conclusionParts.length > 0 ? (
                        <>
                            Based on the analyzed data, this posting cadence shows{' '}
                            <span className="text-white/80">{conclusionParts.join(', ')}</span>.
                        </>
                    ) : (
                        <>The analyzed posting pattern shows moderate characteristics across all measured dimensions.</>
                    )}
                    {' '}This analysis describes the <em>observed temporal patterns</em> in the posting schedule
                    — it does not indicate performance, quality, or effectiveness.
                </p>
                <p className="text-white/40 text-xs mt-3 italic">
                    Note: All metrics are descriptive observations. No recommendations or value judgments are made.
                </p>
            </div>
        </div>
    );
}
