import Link from 'next/link';
import { ArrowLeft, BookOpen, Clock, Calendar, TrendingUp, Repeat } from 'lucide-react';

export const metadata = {
    title: 'Metrics Documentation | Cadence Entropy Analyzer',
    description: 'Understanding the statistical metrics used to analyze posting cadence patterns.',
};

export default function DocsPage() {
    return (
        <main className="min-h-screen bg-neutral-950 text-white p-4 md:p-8 lg:p-12">
            <div className="max-w-4xl mx-auto">
                {/* Header */}
                <div className="mb-12">
                    <Link
                        href="/"
                        className="inline-flex items-center gap-2 text-cyan-400 hover:text-cyan-300 transition mb-6"
                    >
                        <ArrowLeft className="w-4 h-4" />
                        Back to Analyzer
                    </Link>

                    <h1 className="text-4xl font-bold bg-gradient-to-r from-cyan-400 via-purple-400 to-pink-400 bg-clip-text text-transparent mb-4">
                        Metrics Documentation
                    </h1>
                    <p className="text-white/60 text-lg">
                        Understanding the statistical metrics used to analyze temporal posting patterns.
                    </p>
                </div>

                {/* Important Notice */}
                <div className="bg-amber-500/10 border border-amber-500/20 rounded-xl p-6 mb-12">
                    <h2 className="text-amber-400 font-semibold mb-2 flex items-center gap-2">
                        <BookOpen className="w-5 h-5" />
                        Important Note
                    </h2>
                    <p className="text-white/60 text-sm leading-relaxed">
                        This page provides <strong className="text-white/80">mathematical context</strong> for understanding metric values.
                        The reference ranges describe what values <em>represent mathematically</em>, not what is &ldquo;good&rdquo; or &ldquo;bad&rdquo;.
                        Different posting patterns serve different purposes — this system describes patterns, it does not evaluate them.
                    </p>
                </div>

                {/* Metrics */}
                <div className="space-y-12">

                    {/* Hour Entropy */}
                    <MetricSection
                        icon={<Clock className="w-6 h-6 text-cyan-400" />}
                        title="Hour-of-Day Entropy"
                        formula="H = -Σ p(h) × log₂(p(h))"
                        unit="bits"
                        minValue={0}
                        maxValue={4.585}
                        ranges={[
                            { range: '0.0 – 1.0', label: 'Highly Concentrated', description: 'Posts occur within 1-2 specific hours. Example: All posts at 9:00 AM.' },
                            { range: '1.0 – 2.5', label: 'Moderately Concentrated', description: 'Posts spread across 3-6 hours. Example: Morning and afternoon posts.' },
                            { range: '2.5 – 3.5', label: 'Moderately Spread', description: 'Posts distributed across 8-12 hours. Example: Throughout business hours.' },
                            { range: '3.5 – 4.58', label: 'Highly Spread', description: 'Posts distributed across most hours. Example: Round-the-clock activity.' },
                        ]}
                        interpretation="Higher entropy means posts are distributed across more hours of the day. Lower entropy means posts are concentrated in fewer hours. Maximum possible value (4.585 bits) occurs when posts are perfectly uniformly distributed across all 24 hours."
                        example="If 50% of posts occur at 9 AM and 50% at 5 PM, entropy = 1.0 bit. If posts are equally distributed across all 24 hours, entropy = 4.585 bits."
                    />

                    {/* Day Entropy */}
                    <MetricSection
                        icon={<Calendar className="w-6 h-6 text-purple-400" />}
                        title="Day-of-Week Entropy"
                        formula="H = -Σ p(d) × log₂(p(d))"
                        unit="bits"
                        minValue={0}
                        maxValue={2.807}
                        ranges={[
                            { range: '0.0 – 0.7', label: 'Single-Day Focus', description: 'Posts occur on 1-2 days only. Example: Only posting on weekdays.' },
                            { range: '0.7 – 1.5', label: 'Few-Day Pattern', description: 'Posts on 2-3 specific days. Example: Mon/Wed/Fri schedule.' },
                            { range: '1.5 – 2.2', label: 'Multi-Day Spread', description: 'Posts across 4-5 days. Example: Weekdays with occasional weekend.' },
                            { range: '2.2 – 2.81', label: 'Week-Wide Distribution', description: 'Posts distributed across 6-7 days. Example: Daily posting.' },
                        ]}
                        interpretation="Higher entropy means posts are spread across more days of the week. Maximum value (2.807 bits) occurs when posts are uniformly distributed across all 7 days."
                        example="If posts only occur on Mondays, entropy = 0 bits. If posts are equally likely on any day, entropy = 2.807 bits."
                    />

                    {/* Interval Variance */}
                    <MetricSection
                        icon={<TrendingUp className="w-6 h-6 text-pink-400" />}
                        title="Inter-Post Interval Variance"
                        formula="σ² = Σ(xᵢ - μ)² / (n-1)"
                        unit="hours²"
                        minValue={0}
                        maxValue="∞"
                        ranges={[
                            { range: '0 – 36 (σ < 6h)', label: 'Highly Consistent', description: 'Gaps between posts vary by only a few hours. Example: Posting every 24±3 hours.' },
                            { range: '36 – 576 (σ < 24h)', label: 'Moderately Consistent', description: 'Gaps vary within about a day. Example: Posting every 1-2 days.' },
                            { range: '576 – 5184 (σ < 72h)', label: 'Moderate Variation', description: 'Multi-day variation in gaps. Example: Sometimes daily, sometimes every few days.' },
                            { range: '> 5184 (σ > 72h)', label: 'High Variation', description: 'Large swings in posting frequency. Example: Bursts of activity followed by gaps.' },
                        ]}
                        interpretation="Variance measures how much the time gaps between consecutive posts differ from the average. Lower variance indicates more predictable posting rhythm. The standard deviation (σ) is the square root of variance and is often easier to interpret."
                        example="If posts are always exactly 24 hours apart, variance = 0. If posts alternate between 12 hours and 36 hours apart, variance = 288 hours² (σ = 17 hours)."
                    />

                    {/* Repetition Density */}
                    <MetricSection
                        icon={<Repeat className="w-6 h-6 text-amber-400" />}
                        title="Time Slot Repetition Density"
                        formula="R = 1 - (unique_slots / total_posts)"
                        unit="ratio"
                        minValue={0}
                        maxValue={1}
                        ranges={[
                            { range: '0.0 – 0.2', label: 'Low Repetition', description: 'Most posts occur at unique time slots. Example: Varied posting times each day.' },
                            { range: '0.2 – 0.4', label: 'Some Repetition', description: 'Some time slots are reused. Example: Occasional same-time posts.' },
                            { range: '0.4 – 0.7', label: 'Moderate Repetition', description: 'Many posts share time slots. Example: Often posting at the same times.' },
                            { range: '0.7 – 1.0', label: 'High Repetition', description: 'Heavy scheduling patterns. Example: Automated posting at fixed times.' },
                        ]}
                        interpretation="Repetition density measures what proportion of posts occur at time slots (hour:minute) that have been used before. Higher values suggest more scheduled or patterned posting behavior. A time slot is defined as the combination of hour and minute."
                        example="If 10 posts all occur at different times, density = 0. If 10 posts all occur at exactly 9:00 AM, density = 0.9 (9/10 are repeats)."
                    />

                </div>

                {/* How Values Affect Analysis */}
                <div className="mt-16 border-t border-white/10 pt-12">
                    <h2 className="text-2xl font-bold text-white/90 mb-6">How Metrics Interact</h2>

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                        <div className="bg-white/5 rounded-xl p-6">
                            <h3 className="text-cyan-400 font-semibold mb-3">Scheduled Posting Pattern</h3>
                            <ul className="text-sm text-white/60 space-y-2">
                                <li>• <strong className="text-white/80">Low hour entropy</strong> — Posts at specific times</li>
                                <li>• <strong className="text-white/80">Low variance</strong> — Consistent intervals</li>
                                <li>• <strong className="text-white/80">High repetition</strong> — Same time slots reused</li>
                            </ul>
                            <p className="text-xs text-white/40 mt-3">
                                Indicates systematic, possibly automated posting
                            </p>
                        </div>

                        <div className="bg-white/5 rounded-xl p-6">
                            <h3 className="text-purple-400 font-semibold mb-3">Organic Posting Pattern</h3>
                            <ul className="text-sm text-white/60 space-y-2">
                                <li>• <strong className="text-white/80">High hour entropy</strong> — Varied posting times</li>
                                <li>• <strong className="text-white/80">High variance</strong> — Irregular intervals</li>
                                <li>• <strong className="text-white/80">Low repetition</strong> — Unique time slots</li>
                            </ul>
                            <p className="text-xs text-white/40 mt-3">
                                Indicates spontaneous, human-driven posting
                            </p>
                        </div>

                        <div className="bg-white/5 rounded-xl p-6">
                            <h3 className="text-pink-400 font-semibold mb-3">Weekday-Focused Pattern</h3>
                            <ul className="text-sm text-white/60 space-y-2">
                                <li>• <strong className="text-white/80">Low day entropy</strong> — Concentrated on specific days</li>
                                <li>• <strong className="text-white/80">Moderate variance</strong> — Regular weekly rhythm</li>
                                <li>• <strong className="text-white/80">Moderate repetition</strong> — Some scheduling</li>
                            </ul>
                            <p className="text-xs text-white/40 mt-3">
                                Indicates business-hours focused activity
                            </p>
                        </div>

                        <div className="bg-white/5 rounded-xl p-6">
                            <h3 className="text-amber-400 font-semibold mb-3">Burst Posting Pattern</h3>
                            <ul className="text-sm text-white/60 space-y-2">
                                <li>• <strong className="text-white/80">Variable entropy</strong> — Depends on burst timing</li>
                                <li>• <strong className="text-white/80">Very high variance</strong> — Long gaps, then many posts</li>
                                <li>• <strong className="text-white/80">Low repetition</strong> — Different times during bursts</li>
                            </ul>
                            <p className="text-xs text-white/40 mt-3">
                                Indicates campaign-driven or event-based posting
                            </p>
                        </div>
                    </div>
                </div>

                {/* Footer */}
                <div className="mt-16 text-center text-white/30 text-sm">
                    <p>All metrics are descriptive observations. No recommendations or value judgments are made.</p>
                    <Link href="/" className="text-cyan-400 hover:text-cyan-300 transition mt-4 inline-block">
                        ← Return to Analyzer
                    </Link>
                </div>
            </div>
        </main>
    );
}

// Reusable metric section component
function MetricSection({
    icon,
    title,
    formula,
    unit,
    minValue,
    maxValue,
    ranges,
    interpretation,
    example,
}: {
    icon: React.ReactNode;
    title: string;
    formula: string;
    unit: string;
    minValue: number | string;
    maxValue: number | string;
    ranges: Array<{ range: string; label: string; description: string }>;
    interpretation: string;
    example: string;
}) {
    return (
        <section className="border border-white/10 rounded-2xl overflow-hidden">
            {/* Header */}
            <div className="bg-white/5 p-6 flex items-center gap-4">
                {icon}
                <div>
                    <h2 className="text-xl font-semibold text-white/90">{title}</h2>
                    <code className="text-sm text-white/40">{formula}</code>
                </div>
                <div className="ml-auto text-right">
                    <div className="text-sm text-white/40">Range</div>
                    <div className="text-white/70">{minValue} – {maxValue} {unit}</div>
                </div>
            </div>

            {/* Value Ranges */}
            <div className="p-6 border-t border-white/10">
                <h3 className="text-sm font-medium text-white/60 mb-4">Reference Ranges</h3>
                <div className="space-y-3">
                    {ranges.map((r, i) => (
                        <div key={i} className="flex gap-4 text-sm">
                            <div className="w-32 flex-shrink-0 font-mono text-cyan-400/70">{r.range}</div>
                            <div className="w-40 flex-shrink-0 font-medium text-white/80">{r.label}</div>
                            <div className="text-white/50">{r.description}</div>
                        </div>
                    ))}
                </div>
            </div>

            {/* Interpretation */}
            <div className="p-6 border-t border-white/10 bg-white/[0.02]">
                <h3 className="text-sm font-medium text-white/60 mb-2">Interpretation</h3>
                <p className="text-white/50 text-sm leading-relaxed">{interpretation}</p>
            </div>

            {/* Example */}
            <div className="p-6 border-t border-white/10">
                <h3 className="text-sm font-medium text-white/60 mb-2">Example</h3>
                <p className="text-white/50 text-sm leading-relaxed italic">{example}</p>
            </div>
        </section>
    );
}
