/* Pure, guard-claused state helpers for Erim Onay's portfolio UI. */
(function () {
  "use strict";

  function getArchitectureNode(nodes, nodeId) {
    if (!Array.isArray(nodes) || typeof nodeId !== "string" || !nodeId.trim()) {
      return null;
    }
    return nodes.find((node) => node && node.id === nodeId) || null;
  }

  function getControllerSpec(controllers, modeId) {
    if (!Array.isArray(controllers) || typeof modeId !== "string" || !modeId.trim()) {
      return null;
    }
    return controllers.find((item) => item && item.id === modeId) || null;
  }

  function getNextGalleryIndex(currentIndex, delta, total) {
    if (!Number.isInteger(total) || total <= 0) {
      return -1;
    }
    const safeCurrent = Number.isInteger(currentIndex) ? currentIndex : 0;
    const safeDelta = Number.isInteger(delta) ? delta : 0;
    return ((safeCurrent + safeDelta) % total + total) % total;
  }

  function formatCopyStatus(success, email) {
    if (typeof email !== "string" || !email.trim()) {
      return "";
    }
    const cleanEmail = email.trim();
    if (success) {
      return `Copied ${cleanEmail} to clipboard.`;
    }
    return `Clipboard unavailable — copy directly: ${cleanEmail}`;
  }

  window.PORTFOLIO_LOGIC = Object.freeze({
    getArchitectureNode,
    getControllerSpec,
    getNextGalleryIndex,
    formatCopyStatus,
  });
})();
