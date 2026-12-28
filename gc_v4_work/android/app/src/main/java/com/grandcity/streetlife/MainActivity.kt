package com.grandcity.streetlife

import android.Manifest
import android.annotation.SuppressLint
import android.app.AlertDialog
import android.content.Intent
import android.graphics.Color
import android.net.Uri
import android.os.Bundle
import android.content.pm.PackageManager
import android.view.View
import android.view.WindowManager
import android.webkit.GeolocationPermissions
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast
import android.app.Activity

class MainActivity : Activity() {
    private lateinit var webView: WebView
    private val prefs by lazy { getSharedPreferences("grand_city", MODE_PRIVATE) }
    private var pendingGeoOrigin: String? = null
    private var pendingGeoCallback: GeolocationPermissions.Callback? = null

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = Color.rgb(5, 9, 20)
        window.navigationBarColor = Color.rgb(5, 9, 20)
        window.setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE)

        webView = WebView(this)
        webView.setBackgroundColor(Color.rgb(5, 9, 20))
        webView.overScrollMode = View.OVER_SCROLL_NEVER
        webView.isVerticalScrollBarEnabled = false
        webView.isHorizontalScrollBarEnabled = false
        webView.settings.javaScriptEnabled = true
        webView.settings.domStorageEnabled = true
        webView.settings.databaseEnabled = true
        webView.settings.javaScriptCanOpenWindowsAutomatically = false
        webView.settings.setSupportMultipleWindows(false)
        webView.settings.allowFileAccess = false
        webView.settings.allowContentAccess = false
        webView.settings.mediaPlaybackRequiresUserGesture = true
        webView.settings.setGeolocationEnabled(true)
        webView.settings.cacheMode = android.webkit.WebSettings.LOAD_DEFAULT
        webView.webViewClient = object : WebViewClient() {
            override fun shouldOverrideUrlLoading(view: WebView?, request: WebResourceRequest?): Boolean {
                val url = request?.url ?: return false
                return if (url.scheme == "http" || url.scheme == "https") {
                    val currentHost = Uri.parse(currentGameUrl()).host
                    if (url.host == currentHost) false else {
                        runCatching { startActivity(Intent(Intent.ACTION_VIEW, url)) }
                        true
                    }
                } else true
            }
        }
        webView.webChromeClient = object : WebChromeClient() {
            override fun onGeolocationPermissionsShowPrompt(origin: String?, callback: GeolocationPermissions.Callback?) {
                if (checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED ||
                    checkSelfPermission(Manifest.permission.ACCESS_COARSE_LOCATION) == PackageManager.PERMISSION_GRANTED) {
                    callback?.invoke(origin, true, false)
                } else {
                    pendingGeoOrigin = origin
                    pendingGeoCallback = callback
                    requestPermissions(arrayOf(Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION), 42)
                }
            }
            override fun onConsoleMessage(message: android.webkit.ConsoleMessage?): Boolean {
                return super.onConsoleMessage(message)
            }
        }
        setContentView(webView)

        val saved = currentGameUrl()
        if (saved.isBlank() || saved.contains("YOUR-GAME-HOST")) showServerSetup() else loadGame(saved)
    }

    private fun currentGameUrl(): String = prefs.getString("game_url", BuildConfig.DEFAULT_GAME_URL)?.trim().orEmpty()

    private fun showServerSetup() {
        val layout = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(28, 12, 28, 4)
        }
        layout.addView(TextView(this).apply {
            text = "Enter the HTTPS website where Grand City is hosted. The Android app and browser players will use the same multiplayer city server."
            textSize = 15f
        })
        val input = EditText(this).apply {
            hint = "https://your-grand-city-server.onrender.com"
            setSingleLine(true)
            setText(currentGameUrl())
            inputType = android.text.InputType.TYPE_CLASS_TEXT or android.text.InputType.TYPE_TEXT_VARIATION_URI
        }
        layout.addView(input)
        AlertDialog.Builder(this)
            .setTitle("Connect Grand City")
            .setView(layout)
            .setCancelable(false)
            .setPositiveButton("CONNECT") { _, _ ->
                val value = input.text.toString().trim().trimEnd('/')
                val parsed = Uri.parse(value)
                if (parsed.scheme != "https" || parsed.host.isNullOrBlank()) {
                    Toast.makeText(this, "Enter a valid secure HTTPS game address.", Toast.LENGTH_LONG).show()
                    showServerSetup()
                } else {
                    prefs.edit().putString("game_url", value).apply()
                    loadGame(value)
                }
            }
            .setNeutralButton("HELP") { _, _ ->
                Toast.makeText(this, "Deploy the included game server first, then paste its HTTPS address here.", Toast.LENGTH_LONG).show()
                showServerSetup()
            }
            .show()
    }

    private fun loadGame(url: String) {
        webView.loadUrl(url)
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, grantResults: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode == 42) {
            val granted = grantResults.any { it == PackageManager.PERMISSION_GRANTED }
            pendingGeoCallback?.invoke(pendingGeoOrigin, granted, false)
            pendingGeoCallback = null
            pendingGeoOrigin = null
        }
    }

    @Deprecated("Deprecated in Android API")
    override fun onBackPressed() {
        if (::webView.isInitialized && webView.canGoBack()) webView.goBack() else super.onBackPressed()
    }
}
