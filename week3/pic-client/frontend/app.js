const { createApp, computed, ref } = Vue;

function parseFilename(dispositionHeader) {
  if (!dispositionHeader) return null;
  const match = dispositionHeader.match(/filename="?([^";]+)"?/i);
  return match?.[1] || null;
}

function triggerDownload(blob, filename) {
  const href = URL.createObjectURL(blob);
  const anchor = document.createElement('a');
  anchor.href = href;
  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  URL.revokeObjectURL(href);
}

createApp({
  setup() {
    const url = ref('');
    const loading = ref(false);
    const statusText = ref('');
    const statusType = ref('idle');

    const isValidUrl = computed(() => {
      if (!url.value) return false;
      try {
        const parsed = new URL(url.value);
        return parsed.protocol === 'http:' || parsed.protocol === 'https:';
      } catch {
        return false;
      }
    });

    async function submitScreenshot() {
      if (!isValidUrl.value || loading.value) return;

      loading.value = true;
      statusType.value = 'loading';
      statusText.value = '正在截图…';

      try {
        const response = await fetch('/api/screenshot', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ url: url.value }),
        });

        if (!response.ok) {
          let message = '服务异常，请稍后重试';
          try {
            const errorData = await response.json();
            message = errorData.message || errorData.detail?.message || message;
          } catch {
            message = '服务异常，请稍后重试';
          }
          throw new Error(message);
        }

        const blob = await response.blob();
        const filename =
          parseFilename(response.headers.get('content-disposition')) || 'screenshot.png';
        triggerDownload(blob, filename);

        statusType.value = 'success';
        statusText.value = `截图已下载：${filename}`;
      } catch (error) {
        statusType.value = 'error';
        statusText.value = `截图失败：${error.message}`;
      } finally {
        loading.value = false;
      }
    }

    return {
      url,
      loading,
      statusText,
      statusType,
      isValidUrl,
      submitScreenshot,
    };
  },
}).mount('#app');
