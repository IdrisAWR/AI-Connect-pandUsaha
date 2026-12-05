<?php

use App\Http\Controllers\BusinessProfileController;
use App\Http\Controllers\ConsultationController;
use App\Http\Controllers\DocumentController;
use App\Http\Controllers\GuestChatController;
use App\Http\Controllers\PushController;
use App\Http\Controllers\VoiceController;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Route;
use Inertia\Inertia;

Route::get('/', function (Request $request) {
    if ($request->user()) {
        return to_route('dashboard');
    }

    return $request->cookie('seen_welcome') && ! $request->boolean('intro') ? to_route('guest.chat') : Inertia::render('welcome');
})->name('home');

Route::get('ketentuan', fn () => Inertia::render('legal/terms'))->name('terms');
Route::get('privasi', fn () => Inertia::render('legal/privacy'))->name('privacy');

Route::post('suara', VoiceController::class)->middleware('throttle:voice')->name('voice');

Route::middleware('guest')->group(function () {
    Route::get('chat', [GuestChatController::class, 'show'])->name('guest.chat');
    // The session lock stops parallel requests from slipping past the free quota.
    Route::post('chat', [GuestChatController::class, 'send'])->middleware('throttle:guest-chat')->block(60, 10)->name('guest.send');
});

Route::middleware('auth')->group(function () {
    Route::get('dashboard', [ConsultationController::class, 'create'])->name('dashboard');

    Route::controller(DocumentController::class)->prefix('dokumen')->name('documents.')->group(function () {
        Route::get('/', 'index')->name('index');
        Route::post('/', 'store')->name('store');
        Route::put('{document}', 'update')->name('update');
        Route::delete('{document}', 'destroy')->name('destroy');
    });

    Route::controller(PushController::class)->prefix('notifikasi')->name('push.')->group(function () {
        Route::post('/', 'store')->name('store');
        Route::delete('/', 'destroy')->name('destroy');
        Route::post('uji', 'test')->middleware('throttle:ai')->name('test');
    });

    Route::controller(BusinessProfileController::class)->prefix('profil-usaha')->name('business.')->group(function () {
        Route::get('/', 'show')->name('show');
        Route::put('/', 'update')->name('update');
        Route::post('baca', 'refresh')->middleware('throttle:ai')->name('refresh');
        Route::delete('/', 'destroy')->name('destroy');
    });

    Route::controller(ConsultationController::class)->prefix('konsultasi')->name('consultations.')->group(function () {
        Route::post('/', 'store')->middleware('throttle:ai')->name('store');
        Route::get('{consultation}', 'show')->name('show');
        Route::post('{consultation}/pesan', 'message')->middleware('throttle:ai')->name('message');
        Route::post('{consultation}/ringkasan', 'summarize')->middleware('throttle:ai')->name('summarize');
        Route::delete('{consultation}', 'destroy')->name('destroy');
    });
});

require __DIR__.'/settings.php';
require __DIR__.'/auth.php';
