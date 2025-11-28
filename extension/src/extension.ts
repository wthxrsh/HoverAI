import * as vscode from 'vscode';
import * as https from 'https';
import * as http from 'http';
import { URL } from 'url';

interface ExplanationResponse {
    summary: string;
    variables: string[];
    pitfall: string;
}

interface CacheEntry {
    explanation: ExplanationResponse;
    timestamp: number;
}

class HoverAIProvider implements vscode.HoverProvider {
    private cache: Map<string, CacheEntry> = new Map();
    private pendingRequests: Map<string, NodeJS.Timeout> = new Map();
    private readonly CACHE_TTL = 5 * 60 * 1000; // 5 minutes

    async provideHover(
        document: vscode.TextDocument,
        position: vscode.Position,
        token: vscode.CancellationToken
    ): Promise<vscode.Hover | null> {
        const config = vscode.workspace.getConfiguration('hoverai');
        if (!config.get<boolean>('enabled', true)) {
            return null;
        }

        const endpoint = config.get<string>('endpoint', 'http://localhost:3000/explain');
        const hoverDelay = config.get<number>('hoverDelay', 400);

        // Check if there's an active selection
        const selection = vscode.window.activeTextEditor?.selection;
        let codeRange: vscode.Range | undefined;
        let code: string;

        if (selection && !selection.isEmpty && selection.contains(position)) {
            // Use selection if active and contains the hover position
            codeRange = selection;
            code = document.getText(selection);
        } else {
            // Use word range at position
            codeRange = document.getWordRangeAtPosition(position);
            if (!codeRange) {
                return null;
            }
            code = document.getText(codeRange);
        }

        // Get surrounding context (5 lines before and after)
        const contextStart = Math.max(0, codeRange.start.line - 5);
        const contextEnd = Math.min(document.lineCount - 1, codeRange.end.line + 5);
        const contextRange = new vscode.Range(
            new vscode.Position(contextStart, 0),
            new vscode.Position(contextEnd, document.lineAt(contextEnd).text.length)
        );
        const context = document.getText(contextRange);

        // Create cache key
        const cacheKey = `${document.uri.toString()}:${codeRange.start.line}:${codeRange.end.line}:${codeRange.start.character}:${codeRange.end.character}`;

        // Check cache
        const cached = this.cache.get(cacheKey);
        if (cached && Date.now() - cached.timestamp < this.CACHE_TTL) {
            return this.createHover(cached.explanation);
        }

        // Cancel any pending request for this range
        const pending = this.pendingRequests.get(cacheKey);
        if (pending) {
            clearTimeout(pending);
        }

        // Debounce the request, show loading hover immediately, then notify when ready
        return new Promise<vscode.Hover | null>((resolve) => {
            const timeout = setTimeout(async () => {
                this.pendingRequests.delete(cacheKey);
                
                try {
                    // Show loading hover immediately
                    resolve(this.createLoadingHover());

                    // Fetch explanation with timeout
                    const explanation = await Promise.race([
                        this.fetchExplanation(
                            code,
                            context,
                            document.languageId,
                            document.uri.fsPath,
                            endpoint
                        ),
                        new Promise<ExplanationResponse>((_, reject) => 
                            setTimeout(() => reject(new Error('Request timed out after 60 seconds')), 60000)
                        )
                    ]);

                    // Cache the result
                    this.cache.set(cacheKey, {
                        explanation,
                        timestamp: Date.now()
                    });

                    // Show notification when ready
                    vscode.window.showInformationMessage(
                        'HoverAI: Explanation ready! Hover again to see it.',
                        'OK'
                    );
                } catch (error) {
                    console.error('HoverAI error:', error);
                    const errorMsg = error instanceof Error ? error.message : String(error);
                    resolve(this.createErrorHover(error));
                    
                    // Also show notification
                    vscode.window.showErrorMessage(
                        `HoverAI Error: ${errorMsg}`,
                        'OK'
                    );
                }
            }, hoverDelay);

            this.pendingRequests.set(cacheKey, timeout);
        });
    }

    private async fetchExplanation(
        code: string,
        context: string,
        language: string,
        path: string,
        endpoint: string
    ): Promise<ExplanationResponse> {
        return new Promise((resolve, reject) => {
            try {
                const url = new URL(endpoint);
                const isHttps = url.protocol === 'https:';
                const client = isHttps ? https : http;

                const postData = JSON.stringify({
                    code,
                    context,
                    language,
                    path
                });

                const options = {
                    hostname: url.hostname,
                    port: url.port || (isHttps ? 443 : 80),
                    path: url.pathname + url.search,
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Content-Length': Buffer.byteLength(postData)
                    }
                };

                const req = client.request(options, (res) => {
                    let data = '';

                    res.on('data', (chunk) => {
                        data += chunk;
                    });

                    res.on('end', () => {
                        if (res.statusCode && res.statusCode >= 200 && res.statusCode < 300) {
                            try {
                                const jsonData = JSON.parse(data);
                                resolve(jsonData);
                            } catch (parseError) {
                                reject(new Error(`Failed to parse response: ${parseError}`));
                            }
                        } else {
                            reject(new Error(`Backend error (${res.statusCode}): ${data || res.statusMessage}`));
                        }
                    });
                });

                req.on('error', (error) => {
                    reject(new Error(`Cannot connect to backend: ${error.message}. Make sure the backend server is running on ${endpoint}`));
                });

                req.write(postData);
                req.end();
            } catch (error) {
                reject(new Error(`Invalid endpoint URL: ${error}`));
            }
        });
    }

    private createHover(explanation: ExplanationResponse): vscode.Hover {
        const markdown = new vscode.MarkdownString();
        markdown.isTrusted = true;

        // Summary
        markdown.appendMarkdown(`### 📝 Summary\n\n${explanation.summary}\n\n`);

        // Variables
        if (explanation.variables && explanation.variables.length > 0) {
            markdown.appendMarkdown(`### 🔤 Variables\n\n`);
            explanation.variables.forEach(variable => {
                markdown.appendMarkdown(`- \`${variable}\`\n`);
            });
            markdown.appendMarkdown(`\n`);
        }

        // Pitfall
        if (explanation.pitfall && explanation.pitfall.trim()) {
            markdown.appendMarkdown(`### ⚠️ Pitfall\n\n${explanation.pitfall}\n\n`);
        }

        return new vscode.Hover(markdown);
    }


    private createLoadingHover(): vscode.Hover {
        const markdown = new vscode.MarkdownString();
        markdown.isTrusted = true;
        markdown.appendMarkdown(`### ⏳ HoverAI\n\n🔄 Loading explanation...\n\n*This may take 10-30 seconds. A notification will appear when ready.*\n\n*Hover again after the notification to see the explanation.*`);
        return new vscode.Hover(markdown);
    }

    private createErrorHover(error: any): vscode.Hover {
        const markdown = new vscode.MarkdownString();
        markdown.isTrusted = true;
        const errorMsg = error instanceof Error ? error.message : String(error);
        markdown.appendMarkdown(`### ❌ HoverAI Error\n\n${errorMsg}\n\n*Make sure the backend is running on http://localhost:3000*`);
        return new vscode.Hover(markdown);
    }

    public clearCache(): void {
        this.cache.clear();
    }
}

let hoverProvider: HoverAIProvider | null = null;

export function activate(context: vscode.ExtensionContext) {
    console.log('HoverAI extension is now active!');

    hoverProvider = new HoverAIProvider();

    // Register hover provider for all languages
    const disposable = vscode.languages.registerHoverProvider(
        { scheme: 'file' },
        hoverProvider
    );

    context.subscriptions.push(disposable);

    // Command to clear cache
    const clearCacheCommand = vscode.commands.registerCommand('hoverai.clearCache', () => {
        if (hoverProvider) {
            hoverProvider.clearCache();
            vscode.window.showInformationMessage('HoverAI cache cleared');
        }
    });

    context.subscriptions.push(clearCacheCommand);
}

export function deactivate() {
    hoverProvider = null;
}

