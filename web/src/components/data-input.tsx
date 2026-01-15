'use client';

import { useState, useRef } from 'react';
import { cn } from '@/lib/utils';
import { Play, Loader2, Upload, FileText, Trash2, Clock, AlertCircle, Check } from 'lucide-react';

interface DataInputProps {
    onAnalyze: (data: AnalysisData) => void;
    isLoading: boolean;
    className?: string;
}

export interface PostRecord {
    timestamp: string;
    platform: string;
    post_type?: string;
}

export interface AnalysisData {
    platform: string;
    account_id: string;
    records: PostRecord[];
}

// Parse CSV content
function parseCSV(content: string): { headers: string[]; rows: string[][] } {
    const lines = content.trim().split('\n');
    if (lines.length === 0) return { headers: [], rows: [] };

    const headers = lines[0].split(',').map(h => h.trim().toLowerCase().replace(/['"]/g, ''));
    const rows = lines.slice(1).map(line => {
        // Handle quoted values with commas
        const values: string[] = [];
        let current = '';
        let inQuotes = false;

        for (const char of line) {
            if (char === '"') {
                inQuotes = !inQuotes;
            } else if (char === ',' && !inQuotes) {
                values.push(current.trim().replace(/['"]/g, ''));
                current = '';
            } else {
                current += char;
            }
        }
        values.push(current.trim().replace(/['"]/g, ''));
        return values;
    });

    return { headers, rows };
}

// Parse timestamp from various formats
function parseTimestamp(value: string): Date | null {
    if (!value) return null;

    // Try ISO format first
    let date = new Date(value);
    if (!isNaN(date.getTime())) return date;

    // Try common formats
    const patterns = [
        { regex: /^(\d{4})-(\d{2})-(\d{2})\s+(\d{2}):(\d{2})(?::(\d{2}))?$/, parse: (m: RegExpMatchArray) => new Date(`${m[1]}-${m[2]}-${m[3]}T${m[4]}:${m[5]}:${m[6] || '00'}`) },
        { regex: /^(\d{2})\/(\d{2})\/(\d{4})\s+(\d{2}):(\d{2})$/, parse: (m: RegExpMatchArray) => new Date(`${m[3]}-${m[2]}-${m[1]}T${m[4]}:${m[5]}:00`) },
    ];

    for (const { regex, parse } of patterns) {
        const match = value.match(regex);
        if (match) {
            const parsed = parse(match);
            if (!isNaN(parsed.getTime())) return parsed;
        }
    }

    return null;
}

// Detect column type
function detectColumnType(header: string): 'timestamp' | 'platform' | 'post_type' | 'unknown' {
    const h = header.toLowerCase();

    if (['timestamp', 'time', 'date', 'datetime', 'posted_at', 'created_at', 'published_at', 'post_time', 'post_date'].includes(h)) {
        return 'timestamp';
    }
    if (['platform', 'source', 'network', 'channel'].includes(h)) {
        return 'platform';
    }
    if (['type', 'post_type', 'content_type', 'format', 'media_type'].includes(h)) {
        return 'post_type';
    }
    return 'unknown';
}

export function DataInput({ onAnalyze, isLoading, className }: DataInputProps) {
    const fileInputRef = useRef<HTMLInputElement>(null);
    const [records, setRecords] = useState<PostRecord[]>([]);
    const [csvData, setCsvData] = useState<{ headers: string[]; rows: string[][] } | null>(null);
    const [columnMapping, setColumnMapping] = useState<{
        timestamp: number;
        platform: number;
        post_type: number;
    }>({ timestamp: -1, platform: -1, post_type: -1 });
    const [parseError, setParseError] = useState<string | null>(null);
    const [uploadStep, setUploadStep] = useState<'upload' | 'map' | 'ready'>('upload');

    // Handle file upload
    const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
        const file = e.target.files?.[0];
        if (!file) return;

        if (!file.name.endsWith('.csv')) {
            setParseError('Please upload a CSV file');
            return;
        }

        const reader = new FileReader();
        reader.onload = (event) => {
            try {
                const content = event.target?.result as string;
                const { headers, rows } = parseCSV(content);

                if (headers.length === 0) {
                    setParseError('CSV file is empty');
                    return;
                }

                if (rows.length > 200) {
                    setParseError(`CSV has ${rows.length} rows. Maximum is 200.`);
                    return;
                }

                // Auto-detect column mapping
                const autoMapping = { timestamp: -1, platform: -1, post_type: -1 };
                headers.forEach((h, i) => {
                    const type = detectColumnType(h);
                    if (type === 'timestamp' && autoMapping.timestamp === -1) autoMapping.timestamp = i;
                    if (type === 'platform' && autoMapping.platform === -1) autoMapping.platform = i;
                    if (type === 'post_type' && autoMapping.post_type === -1) autoMapping.post_type = i;
                });

                // Store full data in state
                setCsvData({ headers, rows });
                setColumnMapping(autoMapping);
                setUploadStep('map');
                setParseError(null);
            } catch (err) {
                setParseError('Failed to parse CSV file');
            }
        };
        reader.readAsText(file);
    };

    // Apply column mapping and parse records
    const applyMapping = () => {
        if (!csvData) {
            setParseError('No CSV data loaded');
            return;
        }
        if (columnMapping.timestamp === -1) {
            setParseError('Please select a timestamp column');
            return;
        }

        const { rows } = csvData;
        const parsed: PostRecord[] = [];
        const errors: number[] = [];

        rows.forEach((row, i) => {
            const tsValue = row[columnMapping.timestamp];
            const date = parseTimestamp(tsValue);

            if (date) {
                parsed.push({
                    timestamp: date.toISOString(),
                    platform: columnMapping.platform >= 0 ? row[columnMapping.platform]?.toLowerCase() || 'unknown' : 'unknown',
                    post_type: columnMapping.post_type >= 0 ? row[columnMapping.post_type] : undefined,
                });
            } else {
                errors.push(i + 2); // +2 for header row and 1-indexing
            }
        });

        if (parsed.length === 0) {
            setParseError('No valid timestamps found in the selected column');
            return;
        }

        setRecords(parsed);
        setUploadStep('ready');

        if (errors.length > 0) {
            setParseError(`Parsed ${parsed.length} records. Skipped ${errors.length} rows with invalid timestamps.`);
        } else {
            setParseError(null);
        }
    };

    // Reset
    const reset = () => {
        setRecords([]);
        setCsvData(null);
        setColumnMapping({ timestamp: -1, platform: -1, post_type: -1 });
        setUploadStep('upload');
        setParseError(null);
        if (fileInputRef.current) fileInputRef.current.value = '';
    };

    // Submit for analysis
    const handleAnalyze = () => {
        if (records.length < 2) {
            setParseError('Need at least 2 records for analysis');
            return;
        }

        // Determine primary platform
        const platformCounts = new Map<string, number>();
        records.forEach(r => {
            platformCounts.set(r.platform, (platformCounts.get(r.platform) || 0) + 1);
        });
        const primaryPlatform = [...platformCounts.entries()].sort((a, b) => b[1] - a[1])[0]?.[0] || 'unknown';

        const data: AnalysisData = {
            platform: primaryPlatform,
            account_id: 'csv_import',
            records,
        };

        onAnalyze(data);
    };

    return (
        <div className={cn(
            'rounded-2xl border border-white/10 bg-gradient-to-br from-white/10 to-white/5',
            'backdrop-blur-xl p-6 space-y-6',
            className
        )}>
            <div className="flex items-center justify-between">
                <h2 className="text-xl font-semibold text-white/90 flex items-center gap-2">
                    <FileText className="w-5 h-5 text-cyan-400" />
                    CSV Data Import
                </h2>

                {/* Step Indicator */}
                <div className="flex items-center gap-2 text-sm">
                    <span className={cn('px-2 py-0.5 rounded', uploadStep === 'upload' ? 'bg-cyan-500/20 text-cyan-400' : 'text-white/40')}>
                        1. Upload
                    </span>
                    <span className="text-white/20">→</span>
                    <span className={cn('px-2 py-0.5 rounded', uploadStep === 'map' ? 'bg-cyan-500/20 text-cyan-400' : 'text-white/40')}>
                        2. Map
                    </span>
                    <span className="text-white/20">→</span>
                    <span className={cn('px-2 py-0.5 rounded', uploadStep === 'ready' ? 'bg-cyan-500/20 text-cyan-400' : 'text-white/40')}>
                        3. Analyze
                    </span>
                </div>
            </div>

            {/* Step 1: Upload */}
            {uploadStep === 'upload' && (
                <div className="space-y-4">
                    <div
                        onClick={() => fileInputRef.current?.click()}
                        className={cn(
                            'border-2 border-dashed border-white/20 rounded-xl p-8',
                            'flex flex-col items-center justify-center gap-3 cursor-pointer',
                            'hover:border-cyan-500/50 hover:bg-cyan-500/5 transition'
                        )}
                    >
                        <Upload className="w-10 h-10 text-white/40" />
                        <div className="text-center">
                            <p className="text-white/80">Click to upload CSV</p>
                            <p className="text-sm text-white/40">Maximum 200 rows</p>
                        </div>
                    </div>

                    <input
                        ref={fileInputRef}
                        type="file"
                        accept=".csv"
                        onChange={handleFileUpload}
                        className="hidden"
                    />

                    <div className="text-sm text-white/40 space-y-1">
                        <p className="font-medium text-white/60">Expected columns:</p>
                        <ul className="list-disc list-inside space-y-0.5">
                            <li><code className="text-cyan-400">timestamp</code> or <code className="text-cyan-400">datetime</code> — When the post was made</li>
                            <li><code className="text-purple-400">platform</code> — Instagram, LinkedIn, X, etc.</li>
                            <li><code className="text-pink-400">post_type</code> — image, video, text, carousel (optional)</li>
                        </ul>
                    </div>
                </div>
            )}

            {/* Step 2: Column Mapping */}
            {uploadStep === 'map' && csvData && (
                <div className="space-y-4">
                    <p className="text-sm text-white/60">
                        Found {csvData.rows.length} rows. Map the columns below:
                    </p>

                    <div className="grid grid-cols-3 gap-4">
                        {/* Timestamp Column */}
                        <div className="space-y-2">
                            <label className="text-sm text-cyan-400 font-medium">Timestamp *</label>
                            <select
                                value={columnMapping.timestamp}
                                onChange={(e) => setColumnMapping({ ...columnMapping, timestamp: Number(e.target.value) })}
                                className="w-full px-3 py-2 bg-white/10 border border-white/10 rounded-lg text-white/90 text-sm"
                            >
                                <option value={-1}>Select column</option>
                                {csvData.headers.map((h, i) => (
                                    <option key={i} value={i}>{h}</option>
                                ))}
                            </select>
                        </div>

                        {/* Platform Column */}
                        <div className="space-y-2">
                            <label className="text-sm text-purple-400 font-medium">Platform</label>
                            <select
                                value={columnMapping.platform}
                                onChange={(e) => setColumnMapping({ ...columnMapping, platform: Number(e.target.value) })}
                                className="w-full px-3 py-2 bg-white/10 border border-white/10 rounded-lg text-white/90 text-sm"
                            >
                                <option value={-1}>Not mapped</option>
                                {csvData.headers.map((h, i) => (
                                    <option key={i} value={i}>{h}</option>
                                ))}
                            </select>
                        </div>

                        {/* Post Type Column */}
                        <div className="space-y-2">
                            <label className="text-sm text-pink-400 font-medium">Post Type</label>
                            <select
                                value={columnMapping.post_type}
                                onChange={(e) => setColumnMapping({ ...columnMapping, post_type: Number(e.target.value) })}
                                className="w-full px-3 py-2 bg-white/10 border border-white/10 rounded-lg text-white/90 text-sm"
                            >
                                <option value={-1}>Not mapped</option>
                                {csvData.headers.map((h, i) => (
                                    <option key={i} value={i}>{h}</option>
                                ))}
                            </select>
                        </div>
                    </div>

                    {/* Preview Table */}
                    <div className="overflow-x-auto">
                        <table className="w-full text-sm">
                            <thead>
                                <tr className="border-b border-white/10">
                                    {csvData.headers.map((h, i) => (
                                        <th key={i} className={cn(
                                            'px-3 py-2 text-left font-medium',
                                            i === columnMapping.timestamp && 'text-cyan-400',
                                            i === columnMapping.platform && 'text-purple-400',
                                            i === columnMapping.post_type && 'text-pink-400',
                                            i !== columnMapping.timestamp && i !== columnMapping.platform && i !== columnMapping.post_type && 'text-white/40'
                                        )}>
                                            {h}
                                        </th>
                                    ))}
                                </tr>
                            </thead>
                            <tbody>
                                {csvData.rows.slice(0, 5).map((row, i) => (
                                    <tr key={i} className="border-b border-white/5">
                                        {row.map((cell, j) => (
                                            <td key={j} className="px-3 py-2 text-white/60 truncate max-w-[150px]">
                                                {cell || '—'}
                                            </td>
                                        ))}
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>

                    <div className="flex gap-3">
                        <button
                            onClick={reset}
                            className="px-4 py-2 bg-white/10 text-white/60 rounded-lg hover:bg-white/20 transition"
                        >
                            Cancel
                        </button>
                        <button
                            onClick={applyMapping}
                            disabled={columnMapping.timestamp === -1}
                            className={cn(
                                'flex-1 px-4 py-2 rounded-lg font-medium transition',
                                'bg-gradient-to-r from-cyan-500 to-purple-500 text-white',
                                'hover:shadow-lg hover:shadow-purple-500/25',
                                'disabled:opacity-50 disabled:cursor-not-allowed'
                            )}
                        >
                            Apply Mapping
                        </button>
                    </div>
                </div>
            )}

            {/* Step 3: Ready */}
            {uploadStep === 'ready' && (
                <div className="space-y-4">
                    <div className="flex items-center gap-3 p-4 bg-green-500/10 border border-green-500/20 rounded-xl">
                        <Check className="w-6 h-6 text-green-400" />
                        <div>
                            <p className="text-green-400 font-medium">{records.length} records loaded</p>
                            <p className="text-sm text-white/50">
                                {new Set(records.map(r => r.platform)).size} platforms,
                                {records[0].post_type ? ` ${new Set(records.filter(r => r.post_type).map(r => r.post_type)).size} post types` : ' post types not mapped'}
                            </p>
                        </div>
                        <button
                            onClick={reset}
                            className="ml-auto text-white/40 hover:text-white/60"
                        >
                            <Trash2 className="w-5 h-5" />
                        </button>
                    </div>

                    {/* Analyze Button */}
                    <button
                        onClick={handleAnalyze}
                        disabled={isLoading || records.length < 2}
                        className={cn(
                            'w-full py-3 px-6 rounded-xl font-semibold text-white transition-all duration-300',
                            'bg-gradient-to-r from-cyan-500 via-purple-500 to-pink-500',
                            'hover:shadow-lg hover:shadow-purple-500/25 hover:scale-[1.02]',
                            'disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:scale-100',
                            'flex items-center justify-center gap-2'
                        )}
                    >
                        {isLoading ? (
                            <>
                                <Loader2 className="w-5 h-5 animate-spin" />
                                Analyzing...
                            </>
                        ) : (
                            <>
                                <Play className="w-5 h-5" />
                                Analyze {records.length} Posts
                            </>
                        )}
                    </button>
                </div>
            )}

            {/* Error Message */}
            {parseError && (
                <div className={cn(
                    'text-sm rounded-lg p-3 flex items-start gap-2',
                    parseError.includes('Parsed')
                        ? 'text-amber-400 bg-amber-500/10 border border-amber-500/20'
                        : 'text-red-400 bg-red-500/10 border border-red-500/20'
                )}>
                    <AlertCircle className="w-4 h-4 mt-0.5 flex-shrink-0" />
                    {parseError}
                </div>
            )}

            {/* Info Note */}
            <p className="text-xs text-white/30 text-center">
                Analyzes <strong>when posts were made</strong>. Maximum 200 records. All metrics are descriptive only.
            </p>
        </div>
    );
}
