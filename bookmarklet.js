/*
 * eCampus Content Extractor Bookmarklet
 *
 * HOW TO USE:
 * 1. Create a new bookmark in your browser
 * 2. Name it "Extract Content"
 * 3. In the URL/Location field, paste the minified code below
 * 4. Navigate to any eCampus page
 * 5. Click the bookmark to extract content
 *
 * MINIFIED BOOKMARKLET (copy this entire line for the bookmark URL):
 */

// javascript:(function(){var e=document.createElement('div');e.id='ecampus-extractor';e.innerHTML='<div style="position:fixed;top:10px;right:10px;z-index:99999;background:#333;color:#fff;padding:20px;border-radius:10px;font-family:Arial;max-width:400px;max-height:80vh;overflow:auto;box-shadow:0 4px 20px rgba(0,0,0,0.3)"><h3 style="margin:0 0 10px">📚 Content Extractor</h3><button id="ext-capture" style="background:#4CAF50;color:#fff;border:none;padding:10px 20px;margin:5px;cursor:pointer;border-radius:5px">📸 Capture Now</button><button id="ext-auto" style="background:#2196F3;color:#fff;border:none;padding:10px 20px;margin:5px;cursor:pointer;border-radius:5px">🔄 Auto Record</button><button id="ext-download" style="background:#FF9800;color:#fff;border:none;padding:10px 20px;margin:5px;cursor:pointer;border-radius:5px">💾 Download</button><button id="ext-close" style="background:#f44336;color:#fff;border:none;padding:10px 20px;margin:5px;cursor:pointer;border-radius:5px">✖ Close</button><div id="ext-status" style="margin-top:10px;padding:10px;background:#222;border-radius:5px"><small>Ready. Click Capture to start.</small></div><div id="ext-content" style="margin-top:10px;display:none"></div></div>';document.body.appendChild(e);var content=[];var autoInterval=null;function capture(){var c={time:new Date().toISOString(),url:location.href,title:document.title,text:document.body.innerText.substring(0,10000),html:document.body.innerHTML.substring(0,50000)};var iframes=document.querySelectorAll('iframe');iframes.forEach(function(f,i){try{c['iframe_'+i]=f.contentDocument.body.innerText.substring(0,5000)}catch(e){}});content.push(c);document.getElementById('ext-status').innerHTML='<small>✅ Captured '+content.length+' pages</small>'}document.getElementById('ext-capture').onclick=capture;document.getElementById('ext-auto').onclick=function(){if(autoInterval){clearInterval(autoInterval);autoInterval=null;this.textContent='🔄 Auto Record';this.style.background='#2196F3'}else{autoInterval=setInterval(capture,3000);this.textContent='⏹ Stop Auto';this.style.background='#f44336'}};document.getElementById('ext-download').onclick=function(){var blob=new Blob([JSON.stringify(content,null,2)],{type:'application/json'});var a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='ecampus_content_'+Date.now()+'.json';a.click()};document.getElementById('ext-close').onclick=function(){if(autoInterval)clearInterval(autoInterval);document.getElementById('ecampus-extractor').remove()}})();

/*
 * FULL READABLE VERSION:
 */

(function() {
    // Create UI panel
    var panel = document.createElement('div');
    panel.id = 'ecampus-extractor';
    panel.innerHTML = `
        <div style="position:fixed;top:10px;right:10px;z-index:99999;background:#333;color:#fff;
                    padding:20px;border-radius:10px;font-family:Arial;max-width:400px;
                    max-height:80vh;overflow:auto;box-shadow:0 4px 20px rgba(0,0,0,0.3)">
            <h3 style="margin:0 0 10px">📚 eCampus Content Extractor</h3>
            <p style="font-size:12px;opacity:0.7">Navigate through the course and click Capture</p>

            <button id="ext-capture" style="background:#4CAF50;color:#fff;border:none;
                    padding:10px 20px;margin:5px;cursor:pointer;border-radius:5px">
                📸 Capture Page
            </button>

            <button id="ext-auto" style="background:#2196F3;color:#fff;border:none;
                    padding:10px 20px;margin:5px;cursor:pointer;border-radius:5px">
                🔄 Auto Record (3s)
            </button>

            <button id="ext-download" style="background:#FF9800;color:#fff;border:none;
                    padding:10px 20px;margin:5px;cursor:pointer;border-radius:5px">
                💾 Download All
            </button>

            <button id="ext-close" style="background:#f44336;color:#fff;border:none;
                    padding:10px 20px;margin:5px;cursor:pointer;border-radius:5px">
                ✖ Close
            </button>

            <div id="ext-status" style="margin-top:15px;padding:10px;background:#222;border-radius:5px">
                <small>Ready. Navigate and click Capture.</small>
            </div>

            <div id="ext-preview" style="margin-top:10px;max-height:200px;overflow:auto;
                 font-size:11px;background:#222;padding:10px;border-radius:5px;display:none">
            </div>
        </div>
    `;
    document.body.appendChild(panel);

    // Storage for captured content
    var capturedContent = [];
    var autoInterval = null;
    var captureCount = 0;

    // Status update helper
    function updateStatus(msg, type) {
        var status = document.getElementById('ext-status');
        var colors = { success: '#4CAF50', error: '#f44336', info: '#2196F3' };
        status.style.borderLeft = '3px solid ' + (colors[type] || '#fff');
        status.innerHTML = '<small>' + msg + '</small>';
    }

    // Capture current page content
    function capturePage() {
        captureCount++;

        var pageData = {
            captureNumber: captureCount,
            timestamp: new Date().toISOString(),
            url: window.location.href,
            title: document.title,

            // Main page text
            bodyText: document.body.innerText.substring(0, 20000),

            // Try to get specific content areas
            mainContent: '',
            slideContent: '',

            // Metadata
            images: [],
            links: []
        };

        // Try to find main content regions
        var mainRegion = document.querySelector('#region-main, .content, main, [role="main"]');
        if (mainRegion) {
            pageData.mainContent = mainRegion.innerText.substring(0, 10000);
        }

        // Try to find slide content (iSpring specific)
        var slideElements = document.querySelectorAll('.slide, .slide-content, [class*="slide"]');
        slideElements.forEach(function(el) {
            pageData.slideContent += el.innerText + '\n---\n';
        });

        // Get images
        document.querySelectorAll('img').forEach(function(img) {
            if (img.src && !img.src.includes('data:')) {
                pageData.images.push({
                    src: img.src,
                    alt: img.alt || ''
                });
            }
        });

        // Try to extract iframe content (SCORM is often in iframes)
        pageData.iframeContent = [];
        document.querySelectorAll('iframe').forEach(function(iframe, index) {
            try {
                var iframeDoc = iframe.contentDocument || iframe.contentWindow.document;
                pageData.iframeContent.push({
                    index: index,
                    url: iframe.src,
                    text: iframeDoc.body.innerText.substring(0, 10000),
                    title: iframeDoc.title
                });
            } catch (e) {
                pageData.iframeContent.push({
                    index: index,
                    url: iframe.src,
                    error: 'Cross-origin iframe - cannot access content'
                });
            }
        });

        capturedContent.push(pageData);

        updateStatus('✅ Captured page ' + captureCount + ' (' + capturedContent.length + ' total)', 'success');

        // Show preview
        var preview = document.getElementById('ext-preview');
        preview.style.display = 'block';
        preview.innerHTML = '<strong>Latest capture:</strong><br>' +
                           pageData.title + '<br>' +
                           '<em>' + pageData.bodyText.substring(0, 200) + '...</em>';

        return pageData;
    }

    // Toggle auto-recording
    function toggleAutoRecord() {
        var btn = document.getElementById('ext-auto');

        if (autoInterval) {
            clearInterval(autoInterval);
            autoInterval = null;
            btn.textContent = '🔄 Auto Record (3s)';
            btn.style.background = '#2196F3';
            updateStatus('Auto-record stopped', 'info');
        } else {
            // Capture immediately
            capturePage();

            // Then every 3 seconds
            autoInterval = setInterval(function() {
                // Check if URL or content changed
                capturePage();
            }, 3000);

            btn.textContent = '⏹ Stop Recording';
            btn.style.background = '#f44336';
            updateStatus('🔴 Auto-recording every 3 seconds...', 'info');
        }
    }

    // Download all captured content
    function downloadContent() {
        if (capturedContent.length === 0) {
            updateStatus('❌ No content captured yet!', 'error');
            return;
        }

        // Create JSON file
        var jsonData = {
            exportDate: new Date().toISOString(),
            totalPages: capturedContent.length,
            sourceUrl: window.location.origin,
            content: capturedContent
        };

        var blob = new Blob([JSON.stringify(jsonData, null, 2)], { type: 'application/json' });
        var url = URL.createObjectURL(blob);
        var a = document.createElement('a');
        a.href = url;
        a.download = 'ecampus_content_' + Date.now() + '.json';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);

        // Also create a text summary
        var textContent = 'eCampus Content Export\n';
        textContent += '=' .repeat(50) + '\n\n';
        textContent += 'Exported: ' + new Date().toISOString() + '\n';
        textContent += 'Total Pages: ' + capturedContent.length + '\n\n';

        capturedContent.forEach(function(page, i) {
            textContent += '\n' + '='.repeat(50) + '\n';
            textContent += 'PAGE ' + (i + 1) + ': ' + page.title + '\n';
            textContent += 'URL: ' + page.url + '\n';
            textContent += 'Time: ' + page.timestamp + '\n';
            textContent += '-'.repeat(50) + '\n\n';
            textContent += page.bodyText + '\n';

            if (page.iframeContent && page.iframeContent.length > 0) {
                page.iframeContent.forEach(function(iframe) {
                    if (iframe.text) {
                        textContent += '\n[IFRAME CONTENT]\n' + iframe.text + '\n';
                    }
                });
            }
        });

        var textBlob = new Blob([textContent], { type: 'text/plain' });
        var textUrl = URL.createObjectURL(textBlob);
        var textLink = document.createElement('a');
        textLink.href = textUrl;
        textLink.download = 'ecampus_content_' + Date.now() + '.txt';
        document.body.appendChild(textLink);
        textLink.click();
        document.body.removeChild(textLink);
        URL.revokeObjectURL(textUrl);

        updateStatus('✅ Downloaded ' + capturedContent.length + ' pages (JSON + TXT)', 'success');
    }

    // Close panel
    function closePanel() {
        if (autoInterval) {
            clearInterval(autoInterval);
        }
        document.getElementById('ecampus-extractor').remove();
    }

    // Attach event handlers
    document.getElementById('ext-capture').onclick = capturePage;
    document.getElementById('ext-auto').onclick = toggleAutoRecord;
    document.getElementById('ext-download').onclick = downloadContent;
    document.getElementById('ext-close').onclick = closePanel;

    updateStatus('Ready! Navigate through the course and capture pages.', 'info');
})();
