/** SWO-PIPELINES v0.4.0: Persistent IndexedDB map cache (16 GB LRU) + disk cache for AWS Terrain and OSM */
export const V = 'v1';
const DB_NAME = 'swo-pipelines-mapcache';
const STORE_NAME = 'tiles';
const INDEX_NAME = 't';
const CAP = 16 * 2 ** 30; // 16 GB
const EFFECTIVE_CAP_RATIO = 0.8;
const EFFECTIVE_ESRI_CAP = 2 * 2 ** 30; // 2 GiB for Esri tiles
const MAX_AGE_MS = 30 * 24 * 60 * 60 * 1000; // 30 days
const LRU_CHECK_INTERVAL = 50; // check every 50 puts

// Cacheable URL patterns (deny first)
const DENY_HOSTS = [
  'virtualearth.net', 'bing.com',
  'api.cesium.com', 'assets.ion.cesium.com',
  'tile.googleapis.com'
];
const ALLOW_HOSTS = [
  'services.arcgisonline.com', // Esri World Imagery
  's3.amazonaws.com', 'elevation-tiles-prod.s3.amazonaws.com', // AWS Terrain
  'tile.openstreetmap.org', // OSM
  'overpass-api.de', 'overpass.kumi.systems', 'overpass.private.coffee', '127.0.0.1:12346' // Overpass
];
const ALLOW_PATHS = {
  'services.arcgisonline.com': ['/ArcGIS/rest/services/World_Imagery/MapServer/tile/'],
  's3.amazonaws.com': ['/elevation-tiles-prod/terrarium/'],
  'elevation-tiles-prod.s3.amazonaws.com': ['/terrarium/']
};

// LOD cache keys for continent-scale rendering
const LOD_KEY_PREFIX = 'lod:';

let dbPromise = null;
let quotaInfo = { quota: CAP, usage: 0 };
let persisted = false;
let putCount = 0;

async function getDB() {
  if (dbPromise) return dbPromise;

  const openRequest = indexedDB.open(DB_NAME, 1);

  openRequest.onupgradeneeded = (event) => {
    const db = event.target.result;
    if (!db.objectStoreNames.contains(STORE_NAME)) {
      const store = db.createObjectStore(STORE_NAME, { keyPath: 'key' });
      store.createIndex(INDEX_NAME, 't', { unique: false });
    }
  };

  openRequest.onerror = () => {
    console.error('IndexedDB error:', openRequest.error);
    throw openRequest.error;
  };

  dbPromise = new Promise((resolve, reject) => {
    openRequest.onsuccess = () => {
      const db = openRequest.result;

      // Background cleanup of old version keys
      const tx = db.transaction(STORE_NAME, 'readwrite');
      const store = tx.objectStore(STORE_NAME);
      const index = store.index(INDEX_NAME);

      const range = IDBKeyRange.lowerBound(0);
      const cursorRequest = index.openCursor(range);

      cursorRequest.onsuccess = (event) => {
        const cursor = event.target.result;
        if (cursor) {
          const key = cursor.value.key;
          if (!key.startsWith(V + ':')) {
            store.delete(cursor.primaryKey);
          }
          cursor.continue();
        }
      };

      tx.oncomplete = () => resolve(db);
      tx.onerror = () => reject(tx.error);
    };
  });

  return dbPromise;
}

async function estimateQuota() {
  try {
    const estimate = await navigator.storage.estimate();
    quotaInfo = {
      quota: Math.min(CAP, EFFECTIVE_CAP_RATIO * estimate.quota),
      usage: estimate.usage
    };
  } catch (e) {
    console.warn('Storage estimate failed:', e);
    quotaInfo = { quota: CAP, usage: 0 };
  }
}

export function cacheable(url) {
  try {
    const u = new URL(url);

    // Deny first
    if (DENY_HOSTS.some(host => u.hostname.includes(host))) {
      return false;
    }

    // Allow only specific hosts and paths
    if (!ALLOW_HOSTS.some(host => u.hostname.includes(host))) {
      return false;
    }

    // Check path patterns for Esri and AWS
    const hostname = u.hostname.replace('www.', '');
    const path = u.pathname.toLowerCase();

    if (hostname === 'services.arcgisonline.com') {
      return ALLOW_PATHS[hostname].some(p => path.startsWith(p));
    }

    if (hostname.includes('s3.amazonaws.com')) {
      return ALLOW_PATHS[hostname].some(p => path.startsWith(p));
    }

    // OSM and Overpass are allowed by host only
    return true;
  } catch {
    return false;
  }
}

export function diskAllowed(key) {
  return !key.startsWith(V + ':esri:') && !key.startsWith(LOD_KEY_PREFIX);
}

async function get(key) {
  const db = await getDB();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE_NAME, 'readonly');
    const store = tx.objectStore(STORE_NAME);
    const request = store.get(key);

    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
}

async function put(key, value) {
  const db = await getDB();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE_NAME, 'readwrite');
    const store = tx.objectStore(STORE_NAME);

    // Update last-used timestamp
    const record = {
      key,
      t: Date.now(),
      size: value.size,
      blob: value
    };

    const request = store.put(record);

    request.onsuccess = () => {
      putCount++;
      if (putCount % LRU_CHECK_INTERVAL === 0) {
        checkLRU();
      }
      resolve();
    };
    request.onerror = () => reject(request.error);
  });
}

async function del(key) {
  const db = await getDB();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE_NAME, 'readwrite');
    const store = tx.objectStore(STORE_NAME);
    const request = store.delete(key);

    request.onsuccess = () => resolve();
    request.onerror = () => reject(request.error);
  });
}

async function checkLRU() {
  try {
    await estimateQuota();

    // Check total cap first
    if (quotaInfo.usage < quotaInfo.quota * 0.95) {
      return;
    }

    const db = await getDB();
    const tx = db.transaction(STORE_NAME, 'readwrite');
    const store = tx.objectStore(STORE_NAME);
    const index = store.index(INDEX_NAME);

    let totalSize = 0;
    const cursorRequest = index.openCursor(IDBKeyRange.lowerBound(0));

    await new Promise((resolve, reject) => {
      cursorRequest.onsuccess = async (event) => {
        const cursor = event.target.result;
        if (cursor) {
          totalSize += cursor.value.size;
          cursor.continue();
        } else {
          resolve();
        }
      };
      cursorRequest.onerror = () => reject(cursorRequest.error);
    });

    // If we're over cap, evict oldest until under 95%
    if (totalSize > quotaInfo.quota * 0.95) {
      let evictedSize = 0;
      const evictCursor = index.openCursor(IDBKeyRange.lowerBound(0));

      await new Promise((resolve, reject) => {
        evictCursor.onsuccess = async (event) => {
          const cursor = event.target.result;
          if (cursor && totalSize - evictedSize > quotaInfo.quota * 0.95) {
            evictedSize += cursor.value.size;
            store.delete(cursor.primaryKey);
            cursor.continue();
          } else {
            resolve();
          }
        };
        evictCursor.onerror = () => reject(evictCursor.error);
      });
    }

    // Check Esri sub-cap separately
    if (totalSize > EFFECTIVE_ESRI_CAP) {
      let esriSize = 0;
      const esriCursor = index.openCursor(IDBKeyRange.lowerBound(0));

      await new Promise((resolve, reject) => {
        esriCursor.onsuccess = async (event) => {
          const cursor = event.target.result;
          if (cursor && cursor.value.key.startsWith(V + ':esri:')) {
            esriSize += cursor.value.size;
            cursor.continue();
          } else {
            resolve();
          }
        };
        esriCursor.onerror = () => reject(evictCursor.error);
      });

      if (esriSize > EFFECTIVE_ESRI_CAP) {
        let evictedEsriSize = 0;
        const esriEvictCursor = index.openCursor(IDBKeyRange.lowerBound(0));

        await new Promise((resolve, reject) => {
          esriEvictCursor.onsuccess = async (event) => {
            const cursor = event.target.result;
            if (cursor && cursor.value.key.startsWith(V + ':esri:') &&
                esriSize - evictedEsriSize > EFFECTIVE_ESRI_CAP * 0.95) {
              evictedEsriSize += cursor.value.size;
              store.delete(cursor.primaryKey);
              cursor.continue();
            } else {
              resolve();
            }
          };
          esriEvictCursor.onerror = () => reject(esriEvictCursor.error);
        });
      }
    }
  } catch (e) {
    console.error('LRU check failed:', e);
  }
}

async function isLocalhostCacheAvailable() {
  try {
    // Check if we're on localhost by attempting a simple request
    const response = await fetch('/cache/stats');
    return response.ok;
  } catch (e) {
    return false;
  }
}

async function readFromDiskCache(key) {
  try {
    const response = await fetch(`/cache/item?key=${encodeURIComponent(key)}`);
    if (!response.ok || response.status === 204) return null;
    return await response.blob();
  } catch (e) {
    return null;
  }
}

async function writeToDiskCache(key, blob) {
  try {
    const response = await fetch(`/cache/item?key=${encodeURIComponent(key)}`, {
      method: 'PUT',
      body: await blob.arrayBuffer(),
      headers: {
        'Content-Length': blob.size.toString()
      }
    });
    return response.ok;
  } catch (e) {
    return false;
  }
}

export async function cachedBlob(url, key) {
  if (!cacheable(url)) {
    const response = await fetch(url);
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    return response.blob();
  }

  // Try IndexedDB cache first
  let cached = await get(key);
  const now = Date.now();

  if (cached) {
    // Bump timestamp only if older than 1 hour
    if (now - cached.t > 60 * 60 * 1000) {
      cached.t = now;
      await put(key, cached.blob);
    }
    return cached.blob;
  }

  // Try disk cache if available and key is allowed on disk
  const diskAvailable = await isLocalhostCacheAvailable();
  if (diskAvailable && diskAllowed(key)) {
    const diskCached = await readFromDiskCache(key);
    if (diskCached) {
      // Store in IndexedDB as well to keep it fresh
      await put(key, diskCached);
      return diskCached;
    }
  }

  // Cache miss - fetch with concurrency limit
  const response = await fetch(url);
  if (!response.ok) throw new Error(`HTTP ${response.status}`);

  const blob = await response.blob();

  // Store in IndexedDB (always)
  await put(key, blob);

  // Store in disk cache if available and allowed
  if (diskAvailable && diskAllowed(key)) {
    await writeToDiskCache(key, blob);
  }

  return blob;
}

export async function askPersist() {
  try {
    persisted = await navigator.storage.persist();
  } catch (e) {
    console.warn('Persist request failed:', e);
    persisted = false;
  }

  // Retry on first pointerdown
  const retry = () => {
    if (!persisted) {
      askPersist();
      window.removeEventListener('pointerdown', retry);
    }
  };
  window.addEventListener('pointerdown', retry, { once: true });
}

export async function stats() {
  await estimateQuota();

  let count = 0;
  let bytes = 0;
  let esriBytes = 0;
  let lodBytes = 0;

  try {
    const db = await getDB();
    const tx = db.transaction(STORE_NAME, 'readonly');
    const store = tx.objectStore(STORE_NAME);
    const index = store.index(INDEX_NAME);

    const cursorRequest = index.openCursor(IDBKeyRange.lowerBound(0));

    await new Promise((resolve, reject) => {
      cursorRequest.onsuccess = (event) => {
        const cursor = event.target.result;
        if (cursor) {
          count++;
          bytes += cursor.value.size;
          if (cursor.value.key.startsWith(V + ':esri:')) {
            esriBytes += cursor.value.size;
          }
          if (cursor.value.key.startsWith(LOD_KEY_PREFIX)) {
            lodBytes += cursor.value.size;
          }
          cursor.continue();
        } else {
          resolve();
        }
      };
      cursorRequest.onerror = () => reject(cursorRequest.error);
    });
  } catch (e) {
    console.warn('Stats collection failed:', e);
  }

  return {
    bytes,
    count,
    cap: quotaInfo.quota,
    persisted,
    notice: persisted ? 'Cache is persisted' : 'Cache may be cleared by browser',
    esriBytes,
    lodBytes
  };
}

export async function clear() {
  try {
    const db = await getDB();
    const tx = db.transaction(STORE_NAME, 'readwrite');
    const store = tx.objectStore(STORE_NAME);
    store.clear();
  } catch (e) {
    console.error('Clear failed:', e);
  }
}

/**
 * Generate LOD cache key for a resource
 * @param {string} baseKey - The base cache key
 * @param {string} lodLevel - The LOD level ('display' or 'full')
 * @returns {string} The LOD-specific cache key
 */
export function lodKey(baseKey, lodLevel) {
  return `${LOD_KEY_PREFIX}${baseKey}:${lodLevel}`;
}

/**
 * Check if a key is an LOD key
 * @param {string} key - The cache key to check
 * @returns {boolean} True if the key is an LOD key
 */
export function isLodKey(key) {
  return key.startsWith(LOD_KEY_PREFIX);
}

/**
 * Get the base key from an LOD key
 * @param {string} lodKey - The LOD cache key
 * @returns {string|null} The base key or null if not an LOD key
 */
export function getBaseKey(lodKey) {
  if (!isLodKey(lodKey)) return null;
  const parts = lodKey.split(':');
  return parts.slice(2).join(':');
}
