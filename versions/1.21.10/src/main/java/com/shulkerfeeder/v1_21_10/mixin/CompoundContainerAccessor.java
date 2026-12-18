package com.shulkerfeeder.v1_21_10.mixin;

import net.minecraft.world.CompoundContainer;
import net.minecraft.world.Container;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/** Exposes the two halves of a compound container so double chests can be recognized. */
@Mixin(CompoundContainer.class)
public interface CompoundContainerAccessor {
    @Accessor("container1")
    Container shulkerfeeder$getContainer1();

    @Accessor("container2")
    Container shulkerfeeder$getContainer2();
}
